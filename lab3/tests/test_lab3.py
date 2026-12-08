"""Lab 3 tests: levels, Elasticsearch level indices + 6 search combinations, agentic ingestion
through MCP, exhaustive traversal (partial + resume), budget roll-up, non-blocking delegation.

Offline-model: agents are driven by policy fakes (tests/fake_lab3.py); embeddings use the
deterministic hash provider. Requires the local Elasticsearch (skipped if unreachable).
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
import threading
import time
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

PREFIX = f"lab3test-{uuid.uuid4().hex[:6]}"
os.environ.update(EMBED_PROVIDER="hash", EMBED_DIMS="64", LEVELS_INDEX_PREFIX=PREFIX)

import harness.agent as agent_mod  # noqa: E402
import navsearch.profiles  # noqa: E402,F401
from fake_lab3 import deep_policy, exhaustive_policy, factory, ingest_policy, main_policy  # noqa: E402
from harness.limits import Limits  # noqa: E402
from harness.runner import open_store, run_task  # noqa: E402
from navsearch import subtasks  # noqa: E402
from navsearch.config import load_nav_config  # noqa: E402
from navsearch.es_index import LevelIndex  # noqa: E402
from navsearch.levels import Levels  # noqa: E402
from organizer.catalog import Catalog  # noqa: E402
from organizer.config import load_settings  # noqa: E402
from organizer.workspace import ToolError, Workspace  # noqa: E402

CORPUS = ROOT / "fixtures" / "corpus"
SUBSET = ["kestrel_kv_architecture.md", "marlin_log_store.md", "lsm_tuning_guide.txt", "kestrel_ops_manual.md",
          "checkpoint_troubleshooting.md", "raft_consensus_lecture.md", "search_note.md", "empty_placeholder.md",
          "team_alpha/notes.md", "team_beta/notes.md"]


def es_up() -> bool:
    try:
        return LevelIndex(load_nav_config()).es.ping()
    except Exception:  # noqa: BLE001
        return False


pytestmark = pytest.mark.skipif(not es_up(), reason="Elasticsearch not reachable")


@pytest.fixture(scope="module")
def corpus_root(tmp_path_factory):
    """Workspace ingested ONCE by the scripted ingestion agent (real tools + MCP server)."""
    root = tmp_path_factory.mktemp("ws")
    for name in SUBSET:
        d = root / "input" / name
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(CORPUS / "input" / name, d)
    os.environ["WORKSPACE_DIR"] = str(root)
    st = open_store(root)
    st.create_task(task_id="ing", kind="ingest", goal="ingest input", constraints=[], documents=["input"],
                   root=str(root), limits=subtasks.kind_limits("ingest"), search_provider=None)
    st.close()
    agent_mod.MODEL_FACTORY = factory(ingest_policy)
    res = asyncio.run(run_task(root=root, task_id="ing", settings=load_settings(), traces_dir=root / "traces",
                               quiet=True))
    assert res["status"] == "completed", res
    yield root
    LevelIndex(load_nav_config()).drop()


def run(root, tid, policy, msg=None, auto=True):
    agent_mod.MODEL_FACTORY = factory(policy)
    return asyncio.run(run_task(root=root, task_id=tid, settings=load_settings(), traces_dir=root / "traces",
                                user_message=msg, auto_continue=auto, quiet=True, use_mcp=False))


# levels
def test_l1_validation_and_fragments(corpus_root):
    ws = Workspace(corpus_root)
    lv = Levels(ws, Catalog(ws))
    rec = next(r for r in lv.l0_records() if r["path"].endswith("marlin_log_store.md"))
    lines = (corpus_root / rec["path"]).read_text(encoding="utf-8").splitlines()
    # unchanged file -> never rebuilt (no duplicates)
    _, _, outcome = lv.build(rec["document_id"], title="x", description="", summary="y" * 50, keywords=[],
                             sections=[{"title": "all", "start_line": 1, "end_line": len(lines)}])
    assert outcome == "unchanged"
    # every fragment's text equals the file lines at its recorded position
    for f in lv.load_fragments(rec["document_id"]):
        assert f["text"] == "\n".join(lines[f["start_line"] - 1:f["end_line"]])
    # validation: uncovered lines / overlap are rejected (on a fresh copy of the L1)
    lv.l1_path(rec["document_id"]).rename(lv.l1_path(rec["document_id"]).with_suffix(".bak"))
    try:
        with pytest.raises(ToolError) as e:
            lv.build(rec["document_id"], title="t", description="", summary="s" * 50, keywords=[],
                     sections=[{"title": "a", "start_line": 1, "end_line": 5}])
        assert "not covered" in e.value.message
        with pytest.raises(ToolError):
            lv.build(rec["document_id"], title="t", description="", summary="s" * 50, keywords=[],
                     sections=[{"title": "a", "start_line": 1, "end_line": 10},
                               {"title": "b", "start_line": 8, "end_line": len(lines)}])
    finally:
        lv.l1_path(rec["document_id"]).with_suffix(".bak").rename(lv.l1_path(rec["document_id"]))


def test_ingestion_organized_and_indexed(corpus_root):
    ws = Workspace(corpus_root)
    lv = Levels(ws, Catalog(ws))
    recs = lv.l0_records()
    assert not [p for p in (corpus_root / "input").rglob("*") if p.is_file()]
    assert len(recs) == len(SUBSET)
    built = [r for r in recs if r["l1_status"] == "built"]
    assert len(built) == len(SUBSET) - 1          # the empty file has no L1
    idx = LevelIndex(load_nav_config())
    c = idx.counts()
    assert c["l1"] == len(built) and c["l2"] == sum(r["n_fragments"] for r in built)
    ids = idx.ids("l2", "fragment_id")
    assert len(ids) == len(set(ids))
    # document ids are deterministic (content hash) and stable
    assert all(r["document_id"].startswith("doc-") for r in recs)


def test_reingest_same_folder_creates_no_duplicates(corpus_root):
    idx = LevelIndex(load_nav_config())
    before = idx.counts()
    st = open_store(corpus_root)
    st.set_status("ing", "paused", "re-run")
    st.close()
    agent_mod.MODEL_FACTORY = factory(ingest_policy)
    res = asyncio.run(run_task(root=corpus_root, task_id="ing", settings=load_settings(),
                               traces_dir=corpus_root / "traces", quiet=True))
    assert res["status"] == "completed"
    assert idx.counts() == before


def test_new_files_folder_ingestion(corpus_root):
    nf = corpus_root / "new_batch"
    nf.mkdir()
    shutil.copy2(CORPUS / "new_files" / "checkpoint_postmortem_2026-11.md", nf)
    idx = LevelIndex(load_nav_config())
    before = idx.counts()
    st = open_store(corpus_root)
    st.create_task(task_id="ing-new", kind="ingest", goal="ingest new", constraints=[], documents=["new_batch"],
                   root=str(corpus_root), limits=subtasks.kind_limits("ingest"), search_provider=None)
    st.close()
    agent_mod.MODEL_FACTORY = factory(ingest_policy)
    res = asyncio.run(run_task(root=corpus_root, task_id="ing-new", settings=load_settings(),
                               traces_dir=corpus_root / "traces", quiet=True))
    assert res["status"] == "completed"
    after = idx.counts()
    assert after["l0"] == before["l0"] + 1 and after["l2"] > before["l2"]
    assert nf.exists() and not any(nf.iterdir())       # moved, the user's folder itself is kept
    r = idx.fulltext("L2", "ERR-CKPT-5120", page_size=5)
    assert r["total"] >= 1


# six search combinations
def test_six_search_combinations(corpus_root):
    from harness.context import HarnessContext
    from harness.artifacts import ArtifactStore
    from harness.trace import RunTracer
    from navsearch.tools import NavTools
    st = open_store(corpus_root)
    st.create_task(task_id="probe", kind="main", goal="probe", constraints=[], documents=[], root=str(corpus_root),
                   limits=Limits(), search_provider=None)
    ws = Workspace(corpus_root)
    ctx = HarnessContext(task_id="probe", store=st, workspace=ws, catalog=Catalog(ws),
                         artifacts=ArtifactStore(ws.root, st, "probe"),
                         tracer=RunTracer(corpus_root / "traces", "probe", 1), run_no=1, model_name="x")
    nt = NavTools(ctx, navsearch.profiles.make_index(ctx))
    out = {}
    for method, fn in (("fulltext", lambda lv: nt.fulltext("checkpoint schema", lv)),
                       ("grep", lambda lv: nt.grep("ERR-CKPT-4471" if lv == "L2" else "checkpoint", lv)),
                       ("vector", lambda lv: nt.vector("checkpoint schema version mismatch", lv))):
        for lv in ("L1", "L2"):
            r = json.loads(fn(lv))
            assert r["ok"], r
            out[(method, lv)] = r
    g = out[("grep", "L2")]["matches"][0]
    assert g["path"].endswith("checkpoint_troubleshooting.md") and g["fragment_id"]
    # navigation to the control match: L2 fragment holds that exact line
    frag = json.loads(nt.l2_read(fragment_id=g["fragment_id"]))
    assert f"{g['line']}: " in frag["fragments"][0]["text"] and "ERR-CKPT-4471" in frag["fragments"][0]["text"]
    assert out[("fulltext", "L2")]["total_matches"] >= 1 and out[("vector", "L2")]["returned"] >= 1
    st.close()


def test_exhaustive_fulltext_pages_reach_every_match(corpus_root):
    idx = LevelIndex(load_nav_config())
    total, seen, cur = None, [], None
    while True:
        r = idx.fulltext("L2", "compaction", page_size=3, cursor=cur, ranked=False)
        total = r["total"]
        seen += [h["_id"] for h in r["hits"]]
        cur = r["next_cursor"]
        if not cur:
            break
    assert total > 3 and len(seen) == total == len(set(seen))


# exhaustive agent
def test_exhaustive_partial_then_resume(corpus_root):
    st = open_store(corpus_root)
    lim = subtasks.kind_limits("exhaustive").with_overrides(["max_model_calls=4"])
    st.create_task(task_id="exh", kind="exhaustive", goal="List every known limitation in the storage documents.",
                   constraints=[], documents=["storage"], root=str(corpus_root), limits=lim, search_provider=None,
                   meta={"scope_hint": "storage"})
    st.close()
    r1 = run(corpus_root, "exh", exhaustive_policy)
    assert r1["status"] == "paused"
    st = open_store(corpus_root)
    part = st.get_task("exh")["result"]
    assert part["status"] == "partial" and part["coverage"]["pending"] > 0 and part["uncovered"]
    calls_1 = st.usage("exh")["llm_calls"]
    st.set_limits("exh", st.limits("exh").with_overrides(["max_model_calls=60"]))
    st.close()
    r2 = run(corpus_root, "exh", exhaustive_policy)
    assert r2["status"] == "completed"
    st = open_store(corpus_root)
    res = st.get_task("exh")["result"]
    assert res["coverage"]["pending"] == 0 and res["coverage"]["visited"] == res["coverage"]["total"]
    assert st.usage("exh")["llm_calls"] > calls_1               # counters continued, not reset
    # every marked limitation in the storage files of the subset was found (incl. late manual pages)
    exp = json.loads((ROOT / "fixtures" / "expectations.json").read_text())["exhaustive_scope"]["mentions"]
    storage_docs = {r["path"].split("/")[-1] for r in Levels(Workspace(corpus_root)).scope_docs("storage")}
    want = {m["code"] for m in exp if m["marked"] and m["locations"][0]["file"] in storage_docs}
    got = {e["quote"].split("(")[1].split(")")[0] for e in st.evidence("exh") if "Known limitation" in e["quote"]}
    assert want and want <= got
    assert all(t["done"] for t in st.traversals("exh"))
    st.close()


def test_exhaustive_has_no_topk_tools(corpus_root):
    st = open_store(corpus_root)
    st.create_task(task_id="exh-tools", kind="exhaustive", goal="x", constraints=[], documents=[], root=str(corpus_root),
                   limits=Limits(), search_provider=None)
    st.close()
    from harness.profiles import get_profile
    from harness.context import HarnessContext
    from harness.artifacts import ArtifactStore
    from harness.trace import RunTracer
    st = open_store(corpus_root)
    ws = Workspace(corpus_root)
    ctx = HarnessContext(task_id="exh-tools", store=st, workspace=ws, catalog=Catalog(ws),
                         artifacts=ArtifactStore(ws.root, st, "exh-tools"),
                         tracer=RunTracer(corpus_root / "traces", "exh-tools", 1), run_no=1, model_name="x")
    names = {t.name for t in get_profile("exhaustive").build_tools(ctx, None, None, [])}
    assert "search_vector" not in names and "search_fulltext" not in names
    assert {"scope_open", "scope_next", "grep_all", "fulltext_all", "finish_traversal"} <= names
    st.close()


# budgets / delegation
def test_subtask_spending_rolls_up_to_parent(corpus_root):
    st = open_store(corpus_root)
    st.create_task(task_id="par", kind="main", goal="p", constraints=[], documents=[], root=str(corpus_root),
                   limits=Limits(max_model_calls=5), search_provider=None)
    st.create_task(task_id="kid", kind="deep", goal="k", constraints=[], documents=[], root=str(corpus_root),
                   limits=Limits(max_model_calls=50), search_provider=None, parent_task_id="par")
    st.add_usage("kid", llm_input_tokens=1000, llm_calls=2)
    assert st.usage("par")["llm_input_tokens"] == 1000 and st.usage("par")["llm_calls"] == 2
    for _ in range(3):
        assert st.try_consume("kid", "llm_calls", 50)[0]
    ok, u = st.try_consume("kid", "llm_calls", 50)
    assert not ok and u["blocked_by"] == "par"          # parent limit 5 reached
    st.close()


def test_deep_subtask_and_nonblocking_main(corpus_root):
    started = {}

    def thread_launcher(root, task_id, traces_dir):
        def go():
            time.sleep(1.0)    # still running when the main agent's turn returns
            pol = exhaustive_policy if task_id.split("-")[-1].startswith("exha") else deep_policy
            agent_mod.MODEL_FACTORY = factory(pol)
            asyncio.run(run_task(root=root, task_id=task_id, settings=load_settings(), traces_dir=Path(root) / "traces",
                                 quiet=True, use_mcp=False))
        th = threading.Thread(target=go, daemon=True)
        th.start()
        started[task_id] = th
        return {"mode": "test-thread"}

    subtasks.LAUNCHER = thread_launcher
    try:
        st = open_store(corpus_root)
        st.create_task(task_id="chat", kind="main", goal="chat", constraints=[], documents=[], root=str(corpus_root),
                       limits=subtasks.kind_limits("main"), search_provider=None)
        st.close()
        r = run(corpus_root, "chat", main_policy, msg="Do an exhaustive check of the storage documents.", auto=False)
        assert r["status"] == "idle"
        st = open_store(corpus_root)
        kid = st.children("chat")[0]["task_id"]
        assert st.get_task(kid)["status"] in ("queued", "running")      # launch returned before completion
        st.close()
        # the user asks something else meanwhile; the main agent answers directly with a citation
        r = run(corpus_root, "chat", main_policy, msg="What does ERR-CKPT-4471 mean?", auto=False)
        assert r["status"] == "idle"
        started[kid].join(timeout=120)
        r = run(corpus_root, "chat", main_policy, msg=f"result {kid}", auto=False)
        st = open_store(corpus_root)
        res = st.get_task(kid)["result"]
        assert res["status"] == "completed" and res["parent_task_id"] == "chat"
        assert st.usage("chat")["llm_calls"] >= st.usage(kid)["llm_calls"]    # roll-up
        conv = (corpus_root / "reports" / "chat" / "conversation.md").read_text(encoding="utf-8")
        assert "citation check: 1/1 valid" in conv
        st.close()
    finally:
        subtasks.LAUNCHER = subtasks._default_launcher


# regressions from the real runs
def test_validation_error_reason_survives_output_cap(corpus_root):
    """ToolNode echoes all kwargs before the validation reason; with a long argument the reason was
    cut off by the output cap (seen with finish_investigation). ToolGuard keeps only the reason."""
    from types import SimpleNamespace
    from langchain_core.messages import ToolMessage
    from harness.artifacts import ArtifactStore
    from harness.context import HarnessContext
    from harness.guards import ToolGuard
    from harness.trace import RunTracer
    st = open_store(corpus_root)
    if not st.get_task("guard"):
        st.create_task(task_id="guard", kind="deep", goal="g", constraints=[], documents=[], root=str(corpus_root),
                       limits=Limits(), search_provider=None)
    ws = Workspace(corpus_root)
    ctx = HarnessContext(task_id="guard", store=st, workspace=ws, catalog=Catalog(ws),
                         artifacts=ArtifactStore(ws.root, st, "guard"),
                         tracer=RunTracer(corpus_root / "traces", "guard", 1), run_no=1, model_name="x")
    call = {"name": "finish_investigation", "id": "c1", "args": {}}
    long_kwargs = "{'answer': '" + "x" * 40000 + "'}"
    text = (f"Error invoking tool 'finish_investigation' with kwargs {long_kwargs} with error:\n"
            " open_questions: Input should be a valid list\n Please fix the error and try again.")

    async def handler(_req):
        return ToolMessage(content=text, tool_call_id="c1", name="finish_investigation", status="error")
    msg = asyncio.run(ToolGuard(ctx).awrap_tool_call(SimpleNamespace(tool_call=call, state={"messages": []}), handler))
    body = json.loads(msg.content)
    assert body["error"]["code"] == "INVALID_ARGUMENTS" and "open_questions" in body["error"]["message"]
    st.close()


def test_string_lists_and_grep_hint():
    from navsearch.profiles import _as_list
    assert _as_list("- first question\n- second one") == ["first question", "second one"]
    assert _as_list(["a"]) == ["a"] and _as_list(None) == []


def test_embed_usage_parsed_from_mcp_content_blocks():
    from navsearch.profiles import EmbedUsageRecorder
    body = json.dumps({"ok": True, "embed_usage": {"embed_calls": 2, "embed_tokens": 31, "cache_hits": 0}})
    assert EmbedUsageRecorder.usage_from(body)["embed_tokens"] == 31
    assert EmbedUsageRecorder.usage_from([{"type": "text", "text": body}])["embed_calls"] == 2
    assert EmbedUsageRecorder.usage_from("not json") is None
