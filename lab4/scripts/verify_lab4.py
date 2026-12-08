"""Verify Lab 4 from Temporal, the automation/harness state, L0/L1/L2/ES and the report files (no LLM).

    python scripts/verify_lab4.py    -> traces/verify.txt
"""
from __future__ import annotations

import asyncio
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from automation.config import load_auto_config  # noqa: E402
from automation.state import AutoState  # noqa: E402
from harness.runner import open_store  # noqa: E402
from navsearch.config import load_nav_config  # noqa: E402
from navsearch.es_index import LevelIndex  # noqa: E402
from navsearch.levels import Levels  # noqa: E402
from organizer.catalog import Catalog  # noqa: E402
from organizer.workspace import Workspace, file_hash  # noqa: E402

LINES, COUNT = [], Counter()


def check(ok, msg):
    COUNT["PASS" if ok else "FAIL"] += 1
    LINES.append(f"{'PASS' if ok else 'FAIL'}  {msg}")


def head(t):
    LINES.append(f"\n== {t}")


async def temporal_facts(cfg):
    from temporalio.client import Client
    client = await Client.connect(cfg.temporal_address, namespace=cfg.namespace)
    wfs = []
    async for w in client.list_workflows(f"TaskQueue = '{cfg.task_queue}'"):
        wfs.append(w)
    hist = {}
    for w in wfs:
        attempts = []
        async for ev in client.get_workflow_handle(w.id, run_id=w.run_id).fetch_history_events():
            a = ev.activity_task_started_event_attributes
            if ev.HasField("activity_task_started_event_attributes"):
                attempts.append({"attempt": a.attempt, "last_failure": a.last_failure.message or None})
        hist[(w.id, w.run_id)] = attempts
    d = await client.get_schedule_handle(cfg.schedule_id).describe()
    return wfs, hist, d


def main():
    cfg = load_auto_config()
    root = cfg.root
    ws = Workspace(root)
    cat = Catalog(ws)
    lv = Levels(ws, cat)
    st = AutoState(cfg.state_db)
    hs = open_store(root)
    li = LevelIndex(load_nav_config())
    wfs, hist, sched = asyncio.run(temporal_facts(cfg))

    head("Temporal")
    by_type = Counter(w.workflow_type for w in wfs)
    check(by_type["IngestWorkflow"] >= 2 and by_type["TopicReportWorkflow"] >= 2,
          f"workflows on task queue {cfg.task_queue}: {dict(by_type)}")
    sp = sched.schedule.policy
    info = sched.info
    check(sp.overlap.name == "SKIP" and info.num_actions >= 2,
          f"schedule {cfg.schedule_id}: every {[i.every.total_seconds() for i in sched.schedule.spec.intervals]}s, "
          f"overlap {sp.overlap.name}, actions {info.num_actions}, skipped by overlap {info.num_actions_skipped_overlap}")
    sched_ids = [a.action.workflow_id for a in info.recent_actions]
    retried = [(wid, a) for (wid, _), atts in hist.items() for a in atts if a["attempt"] > 1]
    check(any("Heartbeat timeout" in (a["last_failure"] or "") for _, a in retried),
          f"activity retried after a worker crash (heartbeat timeout): {[(w, a['attempt'], a['last_failure']) for w, a in retried][:6]}")

    head("Task 1: automatic ingestion")
    batches = st.batches()
    for b in batches:
        LINES.append(f"      batch {b['batch_id']}: {b['status']}, {len(b['files'])} files, workflow {b['workflow_id']}, "
                     f"harness {b['task_id']}, events {b['events']}")
    check(batches and all(b["status"] == "indexed" for b in batches), f"{len(batches)} batches, all indexed")
    docs = cat.documents()
    hashes = Counter(d["content_hash"] for d in docs)
    check(all(n == 1 for n in hashes.values()), f"no duplicate documents: {len(docs)} catalog entries, unique content hashes")
    missing = []
    for b in batches:
        for f in b["files"]:
            e = next(iter(cat.by_hash(f["content_hash"])), None)
            l1 = lv.load_l1(e["document_id"]) if e else None
            n = li.es.count(index=li.cfg.l2, query={"term": {"document_id": e["document_id"]}})["count"] if l1 else 0
            if not (e and e["current_path"].startswith("data/") and l1 and n == l1["n_fragments"]):
                missing.append(f["name"])
    check(not missing, f"every ingested file is in data/, has L1 and all L2 fragments in ES {missing[:3]}")
    left = [p for b in batches for p in (root / b["folder"]).rglob("*") if p.is_file()]
    check(not left and not [p for p in ws.input_dir.rglob("*") if p.is_file()],
          "no file left behind in input/ or in staged inbox batches")
    dups = list((cfg.inbox / "_duplicates").glob("*")) if (cfg.inbox / "_duplicates").exists() else []
    dup_files = st.q("SELECT path, note FROM files WHERE status='duplicate'")
    ign = st.q("SELECT data FROM log WHERE kind='duplicate_event_ignored'")
    check(len(ign) >= 1, f"{len(ign)} repeated ingestion events rejected by workflow id; {len(dup_files)} duplicate-content "
                         f"files kept in inbox/_duplicates ({len(dups)} files), never re-ingested")
    for t in [x for x in hs.list_tasks() if x["kind"] == "ingest"]:
        u = hs.usage(t["task_id"])
        LINES.append(f"      harness {t['task_id']}: {t['status']}, runs {hs.get_task(t['task_id'])['runs']}, "
                     f"{u['llm_calls']} model calls, {hs.total_tokens(t['task_id']):,} tokens")

    head("Task 2: scheduled topic reports")
    idx = lv.reports_index()
    reps = sorted((root / "data" / "_reports").glob("*.md"))
    runs = [h["run_id"] for h in idx["history"]]
    check(len(reps) == len(idx["history"]) == len(set(runs)) and len(reps) >= 2,
          f"{len(reps)} report files = {len(idx['history'])} history entries, one per run id")
    check(all(r in sched_ids or r.startswith(cfg.schedule_id + "-") for r in runs),
          "every report comes from a Temporal Schedule run (workflow id = schedule id + scheduled time)")
    rep_docs = [d for d in docs if d["current_path"].startswith("data/_reports/")]
    check(len(rep_docs) == len(reps), f"each report registered once in the catalog ({len(rep_docs)})")
    l0 = lv.write_l0()
    rep_l0 = [r for r in l0["records"] if r["kind"] == "report"]
    es_l0 = [li.get("l0", r["document_id"]) for r in rep_l0]
    check(len(rep_l0) == len(reps) and all(es_l0) and all(r["l1_status"] == "built" for r in rep_l0),
          "reports are L0 documents (kind=report) with L1/L2, in ES lab4-l0")
    check(idx["latest"]["run_id"] == idx["history"][-1]["run_id"], f"L0 latest report pointer -> {idx['latest']['path']}")
    prev_scope = None
    for h in idx["history"]:
        tid = h["task_id"]
        items = hs.scope_items(tid)
        paths = [i["path"] for i in items]
        t = hs.get_task(tid)
        text = (root / h["path"]).read_text(encoding="utf-8")
        status_line = re.search(r"\*\*Status:\*\* (\S+)", text).group(1)
        LINES.append(f"      {h['run_id']}: {h['status']}, {h['topics']} topics, scope {len(items)} docs, harness "
                     f"{t['status']} ({t['runs']} runs, {hs.usage(tid)['llm_calls']} calls)")
        check(not any("/_reports/" in p for p in paths), f"{h['run_id']}: generated reports excluded from its scope")
        complete = t["status"] == "completed" and hs.scope_counts(tid)["pending"] == 0
        check((status_line == "COMPLETE") == complete,
              f"{h['run_id']}: label {status_line} matches harness state (completed={complete}, "
              f"pending {hs.scope_counts(tid)['pending']})")
        if prev_scope is not None:
            new = sorted(set(paths) - set(prev_scope))
            if new:
                LINES.append(f"      new documents vs previous report: {new}")
        prev_scope = paths
        check(file_hash(root / h["path"]) == next(d for d in docs if d["current_path"] == h["path"])["content_hash"],
              f"{h['run_id']}: report file unchanged since registration")
    gpu = [h for h in idx["history"] if "gpu_cluster_energy" in (root / h["path"]).read_text(encoding="utf-8")]
    check(bool(gpu) and gpu[0]["run_id"] != idx["history"][0]["run_id"],
          f"the new-topic document appears from report {gpu[0]['run_id'] if gpu else '-'} on (not in the first)")
    pub = st.q("SELECT data FROM log WHERE kind IN ('publish_failed', 'published') ORDER BY id")
    LINES.append(f"      publication log: {[json.loads(r['data']).get('run_id', '')[-9:] + ':' + str(json.loads(r['data']).get('attempt')) for r in pub]}")

    head("Harness limits")
    for t in hs.list_tasks():
        lim = hs.limits(t["task_id"])
        u = hs.usage(t["task_id"])
        ok = hs.total_tokens(t["task_id"]) <= lim.max_total_tokens and u["llm_calls"] <= lim.max_model_calls
        tr = []
        for f in sorted((cfg.traces_dir / t["task_id"]).glob("run*.jsonl")):
            tr += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
        wc = [e for e in tr if e["event"] == "window_check"]
        res = [e for e in tr if e["event"] == "tool_result"]
        over = [e for e in res if e.get("returned_tokens", e["result_tokens"] if not e["offloaded"] else 0) > e["cap_tokens"]]
        check(ok and all(e["estimate_with_margin"] <= e["admissible_input"] for e in wc) and not over,
              f"{t['task_id']}: budget, context window ({len(wc)} checks) and tool-output caps ({len(res)} results) respected")

    head("Secrets")
    hits = [str(f) for base in (cfg.traces_dir, root / "data", root / "levels", ROOT / "fixtures") for f in base.rglob("*")
            if f.is_file() and f.suffix in (".md", ".json", ".jsonl", ".txt", ".log")
            and re.search(r"nvapi-[A-Za-z0-9_-]{10,}|sk-[0-9a-f]{32}", f.read_text(encoding="utf-8", errors="ignore"))]
    check(not hits, f"no API keys in traces/data/levels/fixtures {hits[:3]}")
    LINES.append(f"\nTOTAL: PASS {COUNT['PASS']} / FAIL {COUNT['FAIL']}")
    text = "\n".join(LINES)
    (cfg.traces_dir / "verify.txt").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
