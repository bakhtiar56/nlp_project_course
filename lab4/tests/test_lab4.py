"""Lab 4 end-to-end test against the REAL local Temporal server (docker compose) and Elasticsearch.

Agents are policy-driven fakes (no LLM), embeddings use the hash provider, everything else is real:
detector -> IngestWorkflow -> ingestion agent (harness + MCP) -> L0/L1/L2/ES; TopicReportWorkflow ->
freeze scope -> topics agent -> publish report at L0. Skipped if Temporal or ES is not reachable.
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import sys
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
PREFIX = f"lab4test-{uuid.uuid4().hex[:6]}"
QUEUE = f"lab4-test-{uuid.uuid4().hex[:6]}"
os.environ.update(EMBED_PROVIDER="hash", EMBED_DIMS="64", LEVELS_INDEX_PREFIX=PREFIX, TEMPORAL_TASK_QUEUE=QUEUE,
                  DETECTOR_STABLE_SCANS="2")

from langchain_core.messages import AIMessage  # noqa: E402

import harness.agent as agent_mod  # noqa: E402
from fake_lab3 import call, factory, ingest_policy, last_tool_results  # noqa: E402


def topics_policy(ctx, messages):
    st = ctx.store
    res = last_tool_results(messages)
    if st.scope_counts(ctx.task_id)["pending"]:
        return AIMessage("", tool_calls=[call("topic_scope_next")])
    from automation.topics_profile import topics
    from navsearch.levels import Levels
    if len(topics(ctx)) < 2:
        lv = Levels(ctx.workspace, ctx.catalog)
        groups: dict[str, list] = {}
        for it in st.scope_items(ctx.task_id):
            groups.setdefault(it["path"].split("/")[1], []).append(it["document_id"])
        calls = []
        for folder, ids in sorted(groups.items()):
            f = lv.load_fragments(ids[0])[0]
            quote = next(ln for ln in f["text"].splitlines() if len(ln.strip()) > 20).lstrip("# ").strip()
            calls.append(call("record_topic", topic_id=folder, name=folder.title(), description=f"Docs about {folder}.",
                              document_ids=ids, evidence=[{"fragment_id": f["fragment_id"], "quote": quote}]))
        if len(calls) < 2:
            calls.append(call("record_topic", topic_id="all", name="All", description="Everything.",
                              document_ids=[i["document_id"] for i in st.scope_items(ctx.task_id)]))
        return AIMessage("", tool_calls=calls)
    if res and res[0].get("tool") == "finish_topics" and res[0].get("ok"):
        return AIMessage("done")
    return AIMessage("", tool_calls=[call("finish_topics", summary="Topics by folder (scripted).")])


def services_up() -> bool:
    try:
        from temporalio.client import Client
        asyncio.run(asyncio.wait_for(Client.connect("localhost:7233"), 5))
        from navsearch.config import load_nav_config
        from navsearch.es_index import LevelIndex
        return LevelIndex(load_nav_config()).es.ping()
    except Exception:  # noqa: BLE001
        return False


pytestmark = pytest.mark.skipif(not services_up(), reason="Temporal / Elasticsearch not running")


def test_end_to_end(tmp_path):
    os.environ["WORKSPACE_DIR"] = str(tmp_path)
    os.environ["TRACES_DIR"] = str(tmp_path / "traces")
    from temporalio.client import Client
    from temporalio.worker import Worker

    from automation import activities as acts  # noqa: F401  (registers profiles)
    from automation.config import load_auto_config
    from automation.detector import Detector, ingest_workflow_id, start_ingest
    from automation.state import AutoState
    from automation.workflows import IngestWorkflow, TopicReportWorkflow
    from navsearch.config import load_nav_config
    from navsearch.es_index import LevelIndex
    from navsearch.levels import Levels
    from organizer.catalog import Catalog
    from organizer.workspace import Workspace

    cfg = load_auto_config()
    fx = ROOT / "fixtures"
    (tmp_path / "input").mkdir()
    for n in ("lecture03_inverted_index.md", "raft_consensus_lecture.md", "tern_snapshot_library.md"):
        shutil.copy2(fx / "initial" / n, tmp_path / "input" / n)
    (tmp_path / "input" / "still_writing.md.tmp").write_text("partial")   # ignored by the detector

    def router(settings, ctx):
        pol = {"ingest": ingest_policy, "topics": topics_policy}[ctx.task()["kind"]]
        return factory(pol)(settings, ctx)
    agent_mod.MODEL_FACTORY = router

    async def scenario():
        client = await Client.connect(cfg.temporal_address)
        async with Worker(client, task_queue=QUEUE, workflows=[IngestWorkflow, TopicReportWorkflow],
                          activities=acts.ALL_ACTIVITIES, max_concurrent_activities=2):
            det = Detector(cfg, client)
            r1 = await det.scan_once()                  # first sighting: not yet stable
            r2 = await det.scan_once()                  # unchanged -> complete -> batch + workflow
            assert r1 == {"ready": 0} and r2["files"] == 3 and r2["workflow"] == "started"
            batch = r2["batch"]
            res = await client.get_workflow_handle(ingest_workflow_id(cfg, batch)).result()
            assert res["status"] == "indexed", res
            # duplicate event: same batch id -> Temporal rejects the second start
            assert await start_ingest(client, cfg, AutoState(cfg.state_db), batch, "test replay") == "duplicate"
            # same content dropped again -> kept in inbox/_duplicates, not ingested
            shutil.copy2(fx / "initial" / "raft_consensus_lecture.md", tmp_path / "input" / "raft_copy.md")
            await det.scan_once()
            d = await det.scan_once()
            assert d.get("duplicates") == 1 and list((tmp_path / "inbox" / "_duplicates").iterdir())
            # report 1, with a failure injected after writing the file (retry must not duplicate)
            cfg.faults_file.parent.mkdir(parents=True, exist_ok=True)
            cfg.faults_file.write_text(json.dumps({"publish_report": {"fail_after_write_attempts": 1}}))
            rep1 = await client.execute_workflow(TopicReportWorkflow.run, id="topic-report-test-1", task_queue=QUEUE)
            cfg.faults_file.unlink()
            assert rep1["status"] == "complete" and rep1["publish_attempt"] == 2 and rep1["scope_documents"] == 3
            # corpus grows; report 2 sees the new document but not report 1
            shutil.copy2(fx / "new_topic" / "gpu_cluster_energy_efficiency.md", tmp_path / "input")
            await det.scan_once()
            r3 = await det.scan_once()
            await client.get_workflow_handle(ingest_workflow_id(cfg, r3["batch"])).result()
            rep2 = await client.execute_workflow(TopicReportWorkflow.run, id="topic-report-test-2", task_queue=QUEUE)
            assert rep2["scope_documents"] == 4
            return rep1, rep2

    rep1, rep2 = asyncio.run(scenario())
    ws = Workspace(tmp_path)
    lv = Levels(ws, Catalog(ws))
    reports = sorted((tmp_path / "data" / "_reports").glob("*.md"))
    assert len(reports) == 2                                     # one per run, no duplicate after the retry
    idx = lv.reports_index()
    assert [h["run_id"] for h in idx["history"]] == ["topic-report-test-1", "topic-report-test-2"]
    assert idx["latest"]["run_id"] == "topic-report-test-2"
    l0 = lv.write_l0()
    kinds = {r["path"]: r["kind"] for r in l0["records"]}
    assert sum(1 for k in kinds.values() if k == "report") == 2 and l0["reports"]["latest"]
    assert "gpu_cluster_energy_efficiency" in reports[1].read_text(encoding="utf-8")
    assert "topics_" not in reports[1].read_text(encoding="utf-8").split("## Coverage")[1]   # reports not analysed
    assert sum(1 for d in Catalog(ws).documents() if d["current_path"].startswith("data/_reports/")) == 2
    li = LevelIndex(load_nav_config())
    assert li.counts()["l0"] == len(l0["records"])
    li.drop()
