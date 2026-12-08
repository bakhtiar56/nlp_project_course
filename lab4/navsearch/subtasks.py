"""Non-blocking subagent runtime (Lab 3 delegation).

Choice: NOT DeepAgents. A subagent is a separate harness task (own task_id, thread, prompt, tools,
context and checkpoints) linked to its parent by parent_task_id, executed by a DETACHED worker
process `python -m navsearch.cli worker <task_id>`. Launch returns the task_id immediately; the
main agent keeps talking to the user and later checks status / fetches the result from the
durable task store. Because it is a normal harness task, a subagent can be paused, cancelled and
resumed in a new process (`navsearch.cli resume <task_id>`), and every token/call it spends is also
charged to the parent (TaskStore.add_usage/try_consume roll-up).

Tests replace LAUNCHER with an in-process thread runner (scripted models cannot cross processes).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from harness.limits import Limits
from harness.store import TaskStore

PROJECT_ROOT = Path(__file__).resolve().parent.parent
LIMITS_DIR = PROJECT_ROOT / "limits"

SUBTASK_CONSTRAINTS = [
    "Work only inside the indexed corpus (L0/L1/L2 tools); never invent sources.",
    "Every conclusion must cite L2 evidence (document_id, fragment_id, lines); say explicitly when support is missing.",
    "L1 summaries guide navigation but are not evidence.",
]


def kind_limits(kind: str, overrides: dict | None = None) -> Limits:
    p = LIMITS_DIR / f"{kind}.json"
    base = Limits.from_dict(json.loads(p.read_text(encoding="utf-8"))) if p.exists() else Limits()
    return base.with_overrides([f"{k}={v}" for k, v in (overrides or {}).items()])


def child_limits(store: TaskStore, parent_id: str, kind: str, overrides: dict | None = None) -> Limits:
    """The child's own limits, never larger than what the parent has left (tokens / model calls)."""
    lim = kind_limits(kind, overrides)
    plim, pu = store.limits(parent_id), store.usage(parent_id)
    left_tokens, _ = store.token_headroom(parent_id)
    left_calls = plim.max_model_calls - pu["llm_calls"]
    lim.max_total_tokens = max(0, min(lim.max_total_tokens, left_tokens))
    lim.max_model_calls = max(0, min(lim.max_model_calls, left_calls))
    lim.max_wall_seconds = min(lim.max_wall_seconds, plim.max_wall_seconds)
    return lim


def spawn_worker(root: Path, task_id: str, traces_dir: Path) -> int:
    log_dir = traces_dir / task_id
    log_dir.mkdir(parents=True, exist_ok=True)
    log = open(log_dir / "worker.log", "ab")
    cmd = [sys.executable, "-m", "navsearch.cli", "--root", str(root), "worker", task_id]
    kw = {}
    if os.name == "nt":
        kw["creationflags"] = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    env = dict(os.environ, PYTHONIOENCODING="utf-8", TRACES_DIR=str(traces_dir))
    proc = subprocess.Popen(cmd, cwd=str(PROJECT_ROOT), stdout=log, stderr=subprocess.STDOUT,
                            stdin=subprocess.DEVNULL, env=env, **kw)
    return proc.pid


def _default_launcher(root: Path, task_id: str, traces_dir: Path) -> dict:
    return {"mode": "detached-process", "pid": spawn_worker(root, task_id, traces_dir)}


LAUNCHER = _default_launcher


def launch(store: TaskStore, *, root: Path, traces_dir: Path, parent_id: str, kind: str, assignment: str,
           folder: str | None = None, overrides: dict | None = None) -> dict:
    lim = child_limits(store, parent_id, kind, overrides)
    if lim.max_total_tokens < lim.output_reservation * 4 or lim.max_model_calls < 3:
        return {"ok": False, "error": {"code": "PARENT_BUDGET_EXHAUSTED",
                                       "message": "the parent task has too little budget left for a subagent",
                                       "child_limits": {"max_total_tokens": lim.max_total_tokens,
                                                        "max_model_calls": lim.max_model_calls}}}
    parent = store.get_task(parent_id)
    n = len(store.children(parent_id)) + 1
    task_id = f"{parent_id}-{kind[:4]}{n:02d}"
    corpus_id = parent.get("corpus_id") or (parent.get("meta") or {}).get("corpus_id")
    t = store.create_task(task_id=task_id, kind=kind, goal=assignment, constraints=SUBTASK_CONSTRAINTS,
                          documents=[folder] if folder else [], root=str(root), limits=lim, search_provider=None,
                          parent_task_id=parent_id, corpus_id=corpus_id,
                          meta={"assignment": assignment, "scope_hint": folder, "launched_by": parent_id})
    store.add_usage(parent_id, subtasks_started=1)
    store.event(parent_id, "subtask_launched", {"task_id": task_id, "kind": kind, "assignment": assignment})
    how = LAUNCHER(root, task_id, traces_dir)
    store.set_meta(task_id, launch=how)
    return {"ok": True, "task_id": t["task_id"], "kind": kind, "status": "queued -> running in background",
            "launch": how, "budget": {"max_total_tokens": lim.max_total_tokens, "max_model_calls": lim.max_model_calls}}


def progress(store: TaskStore, task_id: str) -> dict:
    t = store.get_task(task_id)
    u = store.usage(task_id)
    out = {"task_id": task_id, "kind": t["kind"], "status": t["status"], "stop_reason": t["stop_reason"],
           "assignment": (t["meta"] or {}).get("assignment", t["goal"])[:300], "runs": t["runs"],
           "evidence": len(store.evidence(task_id)), "model_calls": u["llm_calls"],
           "tokens": store.total_tokens(task_id), "result_ready": bool(t.get("result"))}
    if t["kind"] == "exhaustive":
        out["coverage"] = store.scope_counts(task_id)
    return out
