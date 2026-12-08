"""Markdown tables of technical counters for the README (from the task store + traces).

    python scripts/report_tables.py > traces/counters.md
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.runner import open_store  # noqa: E402
from navsearch.config import load_nav_config  # noqa: E402
from navsearch.es_index import LevelIndex  # noqa: E402
from navsearch.levels import Levels  # noqa: E402
from organizer.catalog import Catalog  # noqa: E402
from organizer.workspace import Workspace  # noqa: E402


def traces(tid):
    out = []
    for f in sorted((ROOT / "traces" / tid).glob("run*.jsonl")):
        out += [json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()]
    return out


def main():
    root = ROOT / "workspace"
    st = open_store(root)
    ws = Workspace(root)
    lv = Levels(ws, Catalog(ws))
    recs = lv.l0_records()
    built = [r for r in recs if r["l1_status"] == "built"]
    print("### Corpus levels\n")
    print("| level | records | where |\n|---|---|---|")
    c = LevelIndex(load_nav_config()).counts()
    print(f"| L0 documents | {len(recs)} (folders: {dict(Counter(r['folder'] for r in recs))}) | levels/l0.json, ES `{c and 'lab3-l0'}` = {c['l0']} |")
    print(f"| L1 records | {len(built)} ({sum(len(lv.load_l1(r['document_id'])['sections']) for r in built)} sections) | levels/l1/*.json, ES lab3-l1 = {c['l1']} |")
    print(f"| L2 fragments | {sum(r['n_fragments'] for r in built)} | levels/l2/*.jsonl, ES lab3-l2 = {c['l2']} |")
    print("\n### Tasks\n")
    print("| task | kind | parent | status | runs | model calls | tool calls | tokens (in+out) | compactions | "
          "search rounds | evidence | embed calls |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for t in st.list_tasks():
        tid = t["task_id"]
        task = st.get_task(tid)
        u = st.usage(tid)
        print(f"| {tid} | {t['kind']} | {t['parent_task_id'] or '-'} | {t['status']} | {task['runs']} | {u['llm_calls']} | "
              f"{u['tool_calls']} | {st.total_tokens(tid):,} | {len(st.compactions(tid))} | {u.get('search_rounds', 0)} | "
              f"{len(st.evidence(tid))} | {u.get('embed_calls', 0)} |")
    print("\n### Search method x level (from traces)\n")
    combos = Counter()
    for t in st.list_tasks():
        for e in traces(t["task_id"]):
            if e["event"] == "search":
                combos[(t["kind"], e["method"], e["level"], e["mode"])] += 1
    print("| agent | method | level | mode | calls |\n|---|---|---|---|---|")
    for (k, m, lvl, mode), n in sorted(combos.items()):
        print(f"| {k} | {m} | {lvl} | {mode} | {n} |")
    print("\n### Exhaustive coverage\n")
    print("| task | status | fragments visited/total | documents complete | findings | traversals (pages) |")
    print("|---|---|---|---|---|---|")
    for t in st.list_tasks():
        if t["kind"] == "exhaustive":
            cnt = st.scope_counts(t["task_id"])
            tr = st.traversals(t["task_id"])
            trs = "; ".join("{}({}): {} pages, total {}".format(x["tool"], x["args"].get("pattern") or x["args"].get("query"),
                                                                 x["pages_read"], x["total"]) for x in tr) or "-"
            print(f"| {t['task_id']} | {t['status']} | {cnt['visited']}/{cnt['total']} | {cnt['documents_complete']}/"
                  f"{cnt['documents']} | {len(st.evidence(t['task_id']))} | {trs} |")


if __name__ == "__main__":
    main()
