"""Verify Lab 2 invariants for every task in the task root (no LLM).

    python scripts/verify_lab2.py [--root workspace] [--out traces/verify.txt]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.runner import open_store  # noqa: E402
from harness.task_tools import locate_quote  # noqa: E402
from organizer.workspace import file_hash  # noqa: E402

LINES: list[str] = []
COUNT = {"PASS": 0, "FAIL": 0}


def check(ok: bool, msg: str):
    COUNT["PASS" if ok else "FAIL"] += 1
    LINES.append(f"{'PASS' if ok else 'FAIL'}  {msg}")


def traces_for(task_id: str) -> list[list[dict]]:
    runs = []
    for f in sorted((ROOT / "traces" / task_id).glob("run*.jsonl")):
        runs.append([json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()])
    return runs


def verify_task(st, root: Path, t: dict):
    tid = t["task_id"]
    LINES.append(f"\n== {tid} [{t['kind']}] status={t['status']} runs={t['runs']} ({t['stop_reason']})")
    lim = st.limits(tid)
    check(lim.working_context_limit <= lim.model_context_window,
          f"working limit {lim.working_context_limit} <= actual window {lim.model_context_window}")
    runs = traces_for(tid)
    checks = [e for r in runs for e in r if e["event"] == "window_check"]
    calls = [e for r in runs for e in r if e["event"] == "model_call"]
    if checks:
        worst = max(e["estimate_with_margin"] for e in checks)
        check(all(e["estimate_with_margin"] <= e["admissible_input"] for e in checks),
              f"{len(checks)} model calls, every estimate <= admissible input (max {worst})")
    if calls:
        under = [c for c in calls if c["actual_input"] and c["raw_estimate"] < c["actual_input"]]
        check(not under, f"token estimate >= provider-reported input on {len(calls) - len(under)}/{len(calls)} calls "
                         f"(peak actual {max(c['actual_input'] for c in calls)})")
    # usage never resets across runs
    befores = [r[0]["usage_before"] for r in runs if r and r[0]["event"] == "run_start"]
    mono = all(befores[i]["llm_calls"] <= befores[i + 1]["llm_calls"] for i in range(len(befores) - 1))
    check(mono, f"usage accumulates across {len(befores)} run(s): llm_calls at run starts "
                f"{[b['llm_calls'] for b in befores]}")
    u = st.usage(tid)
    check(st.total_tokens(tid) <= lim.max_total_tokens, f"tokens {st.total_tokens(tid)} <= budget {lim.max_total_tokens}")
    check(u["llm_calls"] <= lim.max_model_calls, f"model calls {u['llm_calls']} <= {lim.max_model_calls}")
    check(u["http_requests"] <= lim.max_http_requests, f"HTTP requests {u['http_requests']} <= {lim.max_http_requests}")
    check(u["search_calls"] <= lim.max_search_calls, f"search calls {u['search_calls']} <= {lim.max_search_calls}")
    # tool output bounds
    results = [e for r in runs for e in r if e["event"] == "tool_result"]
    over = [e for e in results if e.get("returned_tokens", e["result_tokens"] if not e["offloaded"] else 0) > e["cap_tokens"]]
    check(not over, f"{len(results)} tool results within their per-call cap "
                    f"({sum(e['offloaded'] for e in results)} offloaded to artifacts)")
    # compactions
    comps = st.compactions(tid)
    if comps:
        ret_ok = all(all(c["data"]["retained"].values()) and len(c["data"]["retained"]) >= 5 for c in comps)
        check(ret_ok, f"{len(comps)} compactions; every one retained all (>=5) pinned constraints/facts")
        check(all(c["data"]["after_tokens"] <= lim.admissible_input for c in comps),
              "post-compaction input <= admissible input for every compaction")
        check(all(c["data"]["tail_starts_with"] != "ToolMessage" for c in comps), "no compaction split a tool call/result pair")
    # evidence
    ev = st.evidence(tid)
    bad = []
    for e in ev:
        p = root / e["source_path"]
        if not p.exists():
            bad.append((e["evidence_id"], "missing file"))
            continue
        lines = p.read_text(encoding="utf-8").splitlines()
        if not locate_quote(lines, e["quote"], e["start_line"], e["end_line"]):
            bad.append((e["evidence_id"], "quote not in source"))
        elif file_hash(p) != e["content_hash"]:
            bad.append((e["evidence_id"], "source changed since recording"))
    if ev:
        check(not bad, f"{len(ev)} evidence records: quote verified in source and content hash unchanged {bad[:3]}")
        keys = [e["op_key"] for e in ev]
        check(len(keys) == len(set(keys)), "no duplicate evidence (operation keys unique)")
    # artifacts integrity
    arts = st.q("SELECT * FROM artifacts WHERE task_id=?", tid)
    broken = [a["artifact_id"] for a in arts if not (root / a["path"]).exists()
              or "sha256:" + hashlib.sha256((a["kind"]).encode() + b"|" + (root / a["path"]).read_bytes()).hexdigest() != a["sha256"]]
    if arts:
        check(not broken, f"{len(arts)} artifacts present with matching content hash {broken[:3]}")
    # web queue
    urls = st.q("SELECT * FROM urls WHERE task_id=?", tid)
    if urls:
        done = [x for x in urls if x["status"] == "done"]
        check(all((root / x["document_path"]).exists() for x in done), f"{len(done)} fetched pages saved in data/web")
        norm = [x["norm_url"] for x in urls]
        check(len(norm) == len(set(norm)), f"queue of {len(urls)} URLs has no duplicates; statuses {st.queue_counts(tid)}")
        check(not any(x["status"] == "running" for x in urls) or t["status"] == "running", "no URL left 'running'")
        q = st.q("SELECT COUNT(*) n FROM queries WHERE task_id=?", tid)[0]["n"]
        check(q >= 1, f"{q} search queries recorded")
        if t["status"] == "completed":
            check(len(done) >= lim.min_sources_read, f"completed with {len(done)} sources read (>= {lim.min_sources_read})")
    # reports
    rep = root / "reports" / tid
    if t["status"] == "completed":
        check((rep / "final_report.md").exists() and len(ev) >= lim.min_evidence and st.sections(tid),
              f"completed: final report, {len(ev)} evidence (>= {lim.min_evidence}), {len(st.sections(tid))} sections")
    elif t["status"] in ("paused", "cancelled", "failed"):
        check((rep / "partial_report.md").exists(), f"{t['status']}: partial report saved ({t['stop_reason']})")
        check(t["status"] != "completed", "stopped task is not reported as completed")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT / "workspace"))
    ap.add_argument("--out", default=str(ROOT / "traces" / "verify.txt"))
    a = ap.parse_args()
    root = Path(a.root).resolve()
    st = open_store(root)
    for t in st.list_tasks():
        verify_task(st, root, st.get_task(t["task_id"]))
    secret_hits = []
    for base in (ROOT / "traces", root / "reports", root / "data", ROOT / "fixtures"):
        for f in base.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".jsonl", ".json", ".txt", ".html"):
                if re.search(r"nvapi-[A-Za-z0-9_-]{10,}|orx_live_|sk-[0-9a-f]{32}", f.read_text(encoding="utf-8", errors="ignore")):
                    secret_hits.append(str(f))
    LINES.append("")
    check(not secret_hits, f"no API keys in traces/reports/data/fixtures {secret_hits[:3]}")
    LINES.append(f"\nTOTAL: PASS {COUNT['PASS']} / FAIL {COUNT['FAIL']}")
    text = "\n".join(LINES)
    Path(a.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
