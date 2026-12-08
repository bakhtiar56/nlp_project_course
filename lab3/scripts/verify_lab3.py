"""Verify Lab 3 invariants from the durable state, Elasticsearch and traces (no LLM).

    python scripts/verify_lab3.py [--root workspace] [--out traces/verify.txt]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.runner import open_store  # noqa: E402
from harness.task_tools import locate_quote  # noqa: E402
from navsearch.config import load_nav_config  # noqa: E402
from navsearch.es_index import LevelIndex  # noqa: E402
from navsearch.levels import Levels  # noqa: E402
from organizer.catalog import Catalog  # noqa: E402
from organizer.workspace import Workspace, file_hash  # noqa: E402

LINES: list[str] = []
COUNT = Counter()


def check(ok, msg):
    COUNT["PASS" if ok else "FAIL"] += 1
    LINES.append(f"{'PASS' if ok else 'FAIL'}  {msg}")


def head(t):
    LINES.append(f"\n== {t}")


def traces(task_id):
    out = []
    for f in sorted((ROOT / "traces" / task_id).glob("run*.jsonl")):
        out += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT / "workspace"))
    ap.add_argument("--out", default=str(ROOT / "traces" / "verify.txt"))
    a = ap.parse_args()
    root = Path(a.root).resolve()
    ws = Workspace(root)
    cat = Catalog(ws)
    lv = Levels(ws, cat)
    st = open_store(root)
    idx = LevelIndex(load_nav_config())

    # corpus / levels
    head("L0/L1/L2 corpus")
    recs = lv.l0_records()
    built = [r for r in recs if r["l1_status"] == "built"]
    n_frag = sum(r["n_fragments"] for r in built)
    folders = Counter(r["folder"] for r in recs)
    check(len(recs) >= 40 and n_frag >= 200, f"corpus: {len(recs)} documents ({len(built)} with L1), {n_frag} L2 "
          f"fragments, folders {dict(folders)}")
    check(not [r for r in recs if r["l1_status"] in ("not_built", "stale")],
          "every non-empty document has a current L1 (empty files: " + str(sum(r['l1_status'] == 'empty' for r in recs)) + ")")
    bad_pos, bad_cov, bad_chain, all_ids = [], [], [], []
    for r in built:
        lines = (root / r["path"]).read_text(encoding="utf-8").splitlines()
        frs = lv.load_fragments(r["document_id"])
        l1 = lv.load_l1(r["document_id"])
        all_ids += [f["fragment_id"] for f in frs]
        cov = set()
        for i, f in enumerate(frs):
            if f["text"] != "\n".join(lines[f["start_line"] - 1:f["end_line"]]):
                bad_pos.append(f["fragment_id"])
            cov.update(range(f["start_line"], f["end_line"] + 1))
            if f["prev_id"] != (frs[i - 1]["fragment_id"] if i else None):
                bad_chain.append(f["fragment_id"])
            sec = next(s for s in l1["sections"] if s["section_id"] == f["section_id"])
            if not (sec["start_line"] <= f["start_line"] and f["end_line"] <= sec["end_line"]) \
                    or f["fragment_id"] not in sec["fragment_ids"]:
                bad_pos.append(f["fragment_id"] + "(section)")
        miss = [i for i, ln in enumerate(lines, 1) if ln.strip() and not ln.strip().startswith("<!-- page") and i not in cov]
        if miss:
            bad_cov.append((r["path"], miss[:5]))
        if l1["content_hash"] != file_hash(root / r["path"]):
            bad_pos.append(r["path"] + "(hash)")
    check(not bad_pos, f"every L2 fragment's text equals the file at its line range and lies in its L1 section {bad_pos[:3]}")
    check(not bad_cov, f"L2 stores ALL text: every non-blank line is in a fragment {bad_cov[:2]}")
    check(not bad_chain and len(all_ids) == len(set(all_ids)), "fragment ids unique; prev/next chain consistent")
    struct = [(r["path"], lv.load_l1(r["document_id"])["structure"]) for r in built]
    differ = [(p, s) for p, s in struct if s["detected_headings"] != s["sections_chosen"]]
    check(len(differ) >= 2, f"content-dependent structure: {len(differ)} documents where the agent's sections differ "
          f"from detected headings, e.g. {[(p.split('/')[-1], s) for p, s in differ[:3]]}")

    # Elasticsearch
    head("Elasticsearch")
    c = idx.counts()
    check(c["l0"] == len(recs) and c["l1"] == len(built) and c["l2"] == n_frag,
          f"ES counts l0={c['l0']} l1={c['l1']} l2={c['l2']} match disk ({len(recs)}/{len(built)}/{n_frag})")
    es_ids = idx.ids("l2", "fragment_id")
    check(len(es_ids) == len(set(es_ids)) and set(es_ids) == set(all_ids), "ES L2 ids unique and equal to disk ids")
    sample = es_ids[:: max(1, len(es_ids) // 40)]
    mism = [i for i in sample if (idx.get("l2", i) or {}).get("text") != (lv.fragment(i) or {}).get("text")]
    check(not mism, f"ES L2 text equals disk for {len(sample)} sampled fragments {mism[:3]}")
    man = ROOT / "fixtures" / "MANIFEST.json"
    if man.exists():
        m = json.loads(man.read_text(encoding="utf-8"))["documents"]
        catd = {d["document_id"]: d for d in cat.documents()}
        diff = [d["document_id"] for d in m if d["document_id"] not in catd
                or catd[d["document_id"]]["content_hash"] != d["content_hash"]]
        check(not diff, f"frozen manifest ({len(m)} documents) matches the catalog ids/hashes {diff[:3]}")

    # tasks
    tasks = [st.get_task(t["task_id"]) for t in st.list_tasks()]
    combos = Counter()
    for t in tasks:
        tid, kind = t["task_id"], t["kind"]
        tr = traces(tid)
        head(f"{tid} [{kind}] status={t['status']} runs={t['runs']} parent={t.get('parent_task_id')}")
        lim = st.limits(tid)
        wc = [e for e in tr if e["event"] == "window_check"]
        if wc:
            check(all(e["estimate_with_margin"] <= e["admissible_input"] for e in wc),
                  f"{len(wc)} model calls, every request estimate <= admissible input {lim.admissible_input}")
        mc = [e for e in tr if e["event"] == "model_call" and e.get("actual_input")]
        if mc:
            check(all(e["raw_estimate"] >= e["actual_input"] for e in mc),
                  f"token estimate >= provider-reported input on {len(mc)} calls (peak {max(e['actual_input'] for e in mc)})")
        u = st.usage(tid)
        check(st.total_tokens(tid) <= lim.max_total_tokens and u["llm_calls"] <= lim.max_model_calls,
              f"usage within limits: tokens {st.total_tokens(tid)}/{lim.max_total_tokens}, calls {u['llm_calls']}/{lim.max_model_calls}")
        res_ev = [e for e in tr if e["event"] == "tool_result"]
        if res_ev:
            over = [e for e in res_ev if e.get("returned_tokens", e["result_tokens"] if not e["offloaded"] else 0) > e["cap_tokens"]]
            check(not over, f"{len(res_ev)} tool results within per-call cap ({sum(e['offloaded'] for e in res_ev)} offloaded to artifacts)")
        comps = st.compactions(tid)
        if comps:
            check(all(x["data"]["after_tokens"] <= lim.admissible_input for x in comps),
                  f"{len(comps)} compactions, all below admissible input afterwards")
        searches = [e for e in tr if e["event"] == "search"]
        for e in searches:
            combos[(kind, e["method"], e["level"])] += 1
        kids = st.children(tid)
        if kids:
            ok = all(st.usage(tid)[k] >= sum(st.usage(c_["task_id"])[k] for c_ in kids) for k in ("llm_calls", "llm_input_tokens"))
            check(ok, f"subtask spending rolled up into this task ({len(kids)} subtasks: "
                      f"{[c_['task_id'] for c_ in kids]})")
        if kind == "ingest":
            check(t["status"] == "completed" or t["status"] == "paused", f"ingestion status {t['status']}")
            l1b = [e for e in tr if e["event"] == "l1_built"]
            check(True, f"{len(l1b)} write_l1 outcomes: {dict(Counter(e['outcome'] for e in l1b))}")
        if kind == "main":
            ans = [e for e in tr if e["event"] == "turn_answer"]
            cc = [e["citation_check"] for e in ans]
            check(all(x["valid"] == x["citations"] for x in cc),
                  f"{len(ans)} answers; citations valid {sum(x['valid'] for x in cc)}/{sum(x['citations'] for x in cc)}")
            dl = [e for e in tr if e["event"] == "delegate"]
            if dl:
                check(all(len(e["assignment"].split()) >= 5 for e in dl),
                      f"{len(dl)} natural-language delegations: " + "; ".join(repr(e['assignment'][:70]) for e in dl))
        if kind in ("deep", "exhaustive"):
            ev = st.evidence(tid)
            badq = [e["evidence_id"] for e in ev if not e.get("fragment_id") or not lv.fragment(e["fragment_id"])
                    or not locate_quote(lv.fragment(e["fragment_id"])["text"].splitlines(), e["quote"], 1, 10**6)]
            check(not badq, f"{len(ev)} evidence/findings, every quote verified in its L2 fragment {badq[:3]}")
            r = t.get("result") or {}
            check(bool(r), f"result for parent: status={r.get('status')} keys={sorted(r)[:12]}")
        if kind == "deep":
            check(st.usage(tid).get("search_rounds", 0) >= 2, f"{st.usage(tid).get('search_rounds', 0)} search rounds")
            lvls = Counter(e["level"] for e in searches)
            check(len(lvls) == 2 or any(e["event"] == "tool_call" and e["tool"] == "l1_open" for e in tr),
                  f"level navigation: searches per level {dict(lvls)}, l1_open/l2_read calls "
                  f"{sum(1 for e in tr if e['event'] == 'tool_call' and e['tool'] in ('l1_open', 'l2_read'))}")
        if kind == "exhaustive":
            forb = [e for e in searches if e["method"] == "vector" or e["mode"] == "ranked"]
            check(not forb, f"no top-k / vector / ranked search in the trace ({len(searches)} unranked traversal pages)")
            cnt = st.scope_counts(tid)
            if t["status"] == "completed":
                check(cnt["pending"] == 0 and all(x["done"] for x in st.traversals(tid)),
                      f"complete coverage: {cnt['visited']}/{cnt['total']} fragments, {cnt['documents_complete']}/"
                      f"{cnt['documents']} documents; traversals complete")
                exp = json.loads((ROOT / "fixtures" / "expectations.json").read_text())["exhaustive_scope"]["mentions"]
                scope_files = {i["path"].split("/")[-1] for i in st.scope_items(tid)}
                quotes = " || ".join(e["quote"] for e in ev)
                want = [m_ for m_ in exp if m_["locations"][0]["file"] in scope_files]
                found = [m_["code"] for m_ in want if (m_["code"] in quotes if m_["marked"]
                         else m_["text"][:45].lower() in quotes.lower())]
                marked = [m_ for m_ in want if m_["marked"]]
                check(all(m_["code"] in found for m_ in marked),
                      f"all {len(marked)} marked control mentions found (incl. late pages); unmarked (semantic) found "
                      f"{len(found) - len(marked)}/{len(want) - len(marked)}; missing {[m_['code'] for m_ in want if m_['code'] not in found]}")
            else:
                r = t.get("result") or {}
                check(r.get("status") in ("partial", "cancelled", "failed") and "uncovered" in r,
                      f"stopped: partial result with remaining scope ({cnt['pending']} fragments pending)")

    head("Search method x level combinations seen in traces")
    for k in sorted(combos):
        LINES.append(f"      {k}: {combos[k]}")
    six = {(m_, l_) for (_k, m_, l_) in combos if _k in ("main", "deep")}
    check(len(six) == 6, f"all six method/level combinations used by main/deep agents: {sorted(six)}")

    head("Secrets")
    hits = []
    for base in (ROOT / "traces", root / "reports", root / "levels", ROOT / "fixtures"):
        for f in base.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".jsonl", ".json", ".txt", ".log"):
                if re.search(r"nvapi-[A-Za-z0-9_-]{10,}|sk-[0-9a-f]{32}|orx_live_", f.read_text(encoding="utf-8", errors="ignore")):
                    hits.append(str(f))
    check(not hits, f"no API keys in traces/reports/levels/fixtures {hits[:3]}")
    LINES.append(f"\nTOTAL: PASS {COUNT['PASS']} / FAIL {COUNT['FAIL']}")
    text = "\n".join(LINES)
    Path(a.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
