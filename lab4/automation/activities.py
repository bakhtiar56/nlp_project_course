"""Temporal Activities: every side effect (LLM agents, MCP/Elasticsearch, filesystem) runs here.

Agent activities run the existing harness task (Lab 2 runner + Lab 3 profiles) in a worker thread
with its own event loop and heartbeat every 10 s. A retried attempt (activity error, worker crash
-> heartbeat timeout) calls run_task for the same harness task_id, which resumes from its
checkpoint with all counters - the budget is never reset. Workflow inputs/outputs are small dicts.

Fault injection for the demo: <root>/automation/faults.json, e.g.
  {"ingest_batch": {"fail_attempts": 1}, "publish_report": {"fail_after_write_attempts": 1},
   "topics_limits": {"max_model_calls": 6}}
"""
from __future__ import annotations

import asyncio
import json
import threading
from datetime import datetime, timezone
from pathlib import Path

from temporalio import activity
from temporalio.exceptions import ApplicationError

from harness.runner import open_store, run_task
from harness.store import TaskStore
from navsearch import profiles as nav_profiles  # noqa: F401  (registers ingest/main/deep/exhaustive)
from navsearch import subtasks
from navsearch.config import load_nav_config
from navsearch.es_index import LevelIndex
from navsearch.levels import Levels
from organizer.catalog import Catalog
from organizer.config import load_settings
from organizer.workspace import Workspace

from . import topics_profile  # noqa: F401  (registers the "topics" profile)
from .config import load_auto_config
from .reports import publish
from .state import AutoState

INGEST_GOAL = ("Organize and ingest every file in '{folder}' into the L0/L1/L2 corpus and Elasticsearch. "
               "Use topic folders by technical subject (storage, checkpointing, search, distributed, ml; "
               "projects, meetings and instructions for such documents); REUSE existing data/ folders and "
               "create a new topic folder only for a genuinely new subject.")


def _faults() -> dict:
    p = load_auto_config().faults_file
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    except ValueError:
        return {}


_LOOP: asyncio.AbstractEventLoop | None = None
_LOOP_LOCK = threading.Lock()


def _agent_loop() -> asyncio.AbstractEventLoop:
    """One long-lived event loop (own thread) for all harness runs of this worker process.
    langchain_openai caches its async HTTP client per process; a fresh asyncio.run() per activity
    left the second run with a client bound to a closed loop ("Event loop is closed")."""
    global _LOOP
    with _LOOP_LOCK:
        if _LOOP is None:
            _LOOP = asyncio.new_event_loop()
            threading.Thread(target=_LOOP.run_forever, name="agent-loop", daemon=True).start()
        return _LOOP


async def _run_harness(task_id: str, *, user_message=None) -> dict:
    """Run/resume one harness task on the agent loop; heartbeat; on cancellation pause it cleanly.
    A harness run that ends 'failed' (exception) raises -> Temporal retries the activity, and the
    retry resumes the same harness task from its checkpoint."""
    cfg = load_auto_config()
    fut = asyncio.run_coroutine_threadsafe(
        run_task(root=cfg.root, task_id=task_id, settings=load_settings(), traces_dir=cfg.traces_dir, quiet=True,
                 user_message=user_message), _agent_loop())
    info = activity.info()
    try:
        while not fut.done():
            st = open_store(cfg.root)
            try:
                u = st.usage(task_id)
                activity.heartbeat({"task_id": task_id, "llm_calls": u["llm_calls"], "attempt": info.attempt})
            finally:
                st.close()
            await asyncio.wait([asyncio.wrap_future(fut)], timeout=10)
    except asyncio.CancelledError:
        st = open_store(cfg.root)
        st.set_control(task_id, "pause")   # the harness stops within ~1 s and checkpoints
        st.close()
        await asyncio.to_thread(lambda: fut.exception(timeout=60) if not fut.cancelled() else None)
        raise
    res = fut.result()
    if res.get("status") == "failed":
        raise ApplicationError(f"harness task {task_id} failed: {res.get('reason')}")
    return res


def _usage(st: TaskStore, task_id: str) -> dict:
    t, u = st.get_task(task_id), st.usage(task_id)
    return {"task_id": task_id, "status": t["status"], "stop_reason": t["stop_reason"], "runs": t["runs"],
            "llm_calls": u["llm_calls"], "tokens": st.total_tokens(task_id), "compactions": len(st.compactions(task_id))}


# task 1: ingestion
@activity.defn
async def ingest_batch(batch_id: str) -> dict:
    cfg = load_auto_config()
    info = activity.info()
    state = AutoState(cfg.state_db)
    b = state.batch(batch_id)
    if b is None:
        raise ApplicationError(f"unknown batch {batch_id}", non_retryable=True)
    task_id = b["task_id"]
    st = open_store(cfg.root)
    t = st.get_task(task_id)
    if t is None:
        st.create_task(task_id=task_id, kind="ingest", goal=INGEST_GOAL.format(folder=b["folder"]),
                       constraints=["Classify by content; never delete files.",
                                    "Every non-empty document gets L1 (summary + sections) and indexed L2."],
                       documents=[b["folder"]], root=str(cfg.root), limits=subtasks.kind_limits("ingest"),
                       search_provider=None, corpus_id="lab4-corpus",
                       meta={"batch_id": batch_id, "workflow_id": info.workflow_id})
    elif t["status"] in ("paused", "failed", "running"):
        st.event(task_id, "temporal_attempt", {"attempt": info.attempt, "workflow_id": info.workflow_id})
    st.close()
    state.set_batch(batch_id, "ingesting")
    state.log("ingest_attempt", batch_id=batch_id, attempt=info.attempt, task_id=task_id,
              workflow_id=info.workflow_id, run_id=info.workflow_run_id)
    f = _faults().get("ingest_batch", {})
    if info.attempt <= int(f.get("fail_attempts", 0)) and batch_id in f.get("batches", [batch_id]):
        raise ApplicationError(f"injected failure (attempt {info.attempt})")
    res = await _run_harness(task_id)
    st = open_store(cfg.root)
    out = _usage(st, task_id)
    st.close()
    out["harness_result"] = res.get("status")
    out["attempt"] = info.attempt
    return out


@activity.defn
async def verify_batch(batch_id: str) -> dict:
    """Deterministic check: every file of the batch is catalogued, has L1 and its L2 is in ES."""
    cfg = load_auto_config()
    state = AutoState(cfg.state_db)
    b = state.batch(batch_id)
    ws = Workspace(cfg.root)
    cat = Catalog(ws)
    lv = Levels(ws, cat)
    idx = LevelIndex(load_nav_config())
    docs = []
    for f in b["files"]:
        e = next(iter(cat.by_hash(f["content_hash"])), None)
        l1 = lv.load_l1(e["document_id"]) if e else None
        n_es = idx.es.count(index=idx.cfg.l2, query={"term": {"document_id": e["document_id"]}})["count"] if l1 else 0
        ok = bool(e and e["current_path"].startswith("data/") and (e.get("size_bytes") == 0 or
                                                                    (l1 and n_es == l1["n_fragments"])))
        docs.append({"file": f["name"], "document_id": e["document_id"] if e else None,
                     "path": e["current_path"] if e else None, "fragments": l1["n_fragments"] if l1 else 0,
                     "es_fragments": n_es, "ok": ok})
        state.set_file(f["name"], f["content_hash"], batch_id, "indexed" if ok else "incomplete",
                       e["document_id"] if e else "")
    left = [p.name for p in (cfg.root / b["folder"]).rglob("*") if p.is_file()]
    complete = all(d["ok"] for d in docs) and not left
    return {"batch_id": batch_id, "complete": complete, "documents": docs, "files_left": left}


@activity.defn
async def record_batch(batch_id: str, status: str, result: dict) -> None:
    AutoState(load_auto_config().state_db).set_batch(batch_id, status, result)


# task 2: topic report
@activity.defn
async def freeze_scope(run: dict) -> dict:
    """Freeze the L0 document list for this run (reports excluded) into the topics harness task.
    Idempotent: a retry finds the task and its registry and returns the same snapshot."""
    cfg = load_auto_config()
    task_id = run["task_id"]
    st = open_store(cfg.root)
    try:
        t = st.get_task(task_id)
        if t is None:
            ws = Workspace(cfg.root)
            lv = Levels(ws, Catalog(ws))
            docs = [r for r in lv.l0_records() if r["kind"] != "report" and r["l1_status"] == "built"]
            lim = subtasks.kind_limits("topics", _faults().get("topics_limits"))
            st.create_task(task_id=task_id, kind="topics", goal="Build the topic map of the frozen corpus snapshot: "
                           "main topics, descriptions, documents per topic and L2 evidence.", constraints=[
                               "Generated reports are not part of the corpus.", "Cite L2 quotes for topics."],
                           documents=[], root=str(cfg.root), limits=lim, search_provider=None, corpus_id="lab4-corpus",
                           meta={"run_id": run["run_id"], "workflow_id": run["workflow_id"],
                                 "frozen_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat()})
            st.scope_init(task_id, [{"fragment_id": d["document_id"], "document_id": d["document_id"],
                                     "path": d["path"], "start_line": 1, "end_line": max(1, d["n_lines"])} for d in docs])
        t = st.get_task(task_id)
        items = st.scope_items(task_id)
    finally:
        st.close()
    AutoState(cfg.state_db).upsert_report(run["run_id"], workflow_id=run["workflow_id"], task_id=task_id,
                                          status="analysing", scope_documents=len(items))
    return {"task_id": task_id, "documents": len(items), "frozen_at": t["meta"].get("frozen_at"),
            "excluded_reports": True}


@activity.defn
async def run_topic_agent(run: dict) -> dict:
    cfg = load_auto_config()
    info = activity.info()
    AutoState(cfg.state_db).log("topics_attempt", run_id=run["run_id"], attempt=info.attempt, task_id=run["task_id"])
    st = open_store(cfg.root)
    t = st.get_task(run["task_id"])
    st.close()
    if t["status"] in ("completed", "cancelled"):
        res = {"status": t["status"]}
    else:
        res = await _run_harness(run["task_id"])
    st = open_store(cfg.root)
    out = _usage(st, run["task_id"])
    st.close()
    out["attempt"] = info.attempt
    out["harness_result"] = res.get("status")
    return out


@activity.defn
async def publish_report(run: dict) -> dict:
    cfg = load_auto_config()
    info = activity.info()
    state = AutoState(cfg.state_db)
    f = _faults().get("publish_report", {})
    fail = info.attempt <= int(f.get("fail_after_write_attempts", 0))
    state.x("UPDATE reports SET publish_attempts=? WHERE run_id=?", info.attempt, run["run_id"])
    try:
        res = await asyncio.to_thread(publish, cfg.root, run["task_id"],
                                      {"run_id": run["run_id"], "workflow_id": run["workflow_id"],
                                       "scheduled_at": run.get("scheduled_at"), "frozen_at": run.get("frozen_at")},
                                      fail)
    except RuntimeError as exc:
        state.log("publish_failed", run_id=run["run_id"], attempt=info.attempt, error=str(exc))
        raise ApplicationError(str(exc)) from exc
    state.upsert_report(run["run_id"], path=res["path"], document_id=res["document_id"], status=res["status"],
                        topics=res["topics"], content_hash=res["content_hash"])
    state.log("published", run_id=run["run_id"], attempt=info.attempt, **{k: res[k] for k in
              ("path", "document_id", "file_written", "catalog_created", "l1_outcome", "status")})
    res["attempt"] = info.attempt
    return res


ALL_ACTIVITIES = [ingest_batch, verify_batch, record_batch, freeze_scope, run_topic_agent, publish_report]
