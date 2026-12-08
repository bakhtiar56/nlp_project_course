"""Repeat L1 build + ES indexing for every built document and show that nothing is duplicated.

    python scripts/reindex_idempotency.py [--root workspace]   -> traces/reindex_idempotency.txt

write_l1 on an unchanged file returns 'unchanged' (no rebuild); index_levels overwrites records
keyed by document_id / fragment_id. Embeddings come from the cache (no API calls for unchanged text).
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from navsearch.config import load_nav_config  # noqa: E402
from navsearch.embed import Embedder  # noqa: E402
from navsearch.es_index import LevelIndex  # noqa: E402
from navsearch.levels import Levels  # noqa: E402
from organizer.catalog import Catalog  # noqa: E402
from organizer.workspace import Workspace  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT / "workspace"))
    root = Path(ap.parse_args().root).resolve()
    ws = Workspace(root)
    lv = Levels(ws, Catalog(ws))
    cfg = load_nav_config()
    idx = LevelIndex(cfg, Embedder(cfg, root / ".harness" / "embeddings.db"))
    before = idx.counts()
    ids_before = sorted(idx.ids("l2", "fragment_id"))
    outcomes = Counter()
    for r in lv.l0_records():
        if r["l1_status"] != "built":
            continue
        l1 = lv.load_l1(r["document_id"])
        _, _, outcome = lv.build(r["document_id"], title=l1["title"], description=l1["description"],
                                 summary=l1["summary"], keywords=l1["keywords"],
                                 sections=[{"title": s["title"], "start_line": s["start_line"],
                                            "end_line": s["end_line"]} for s in l1["sections"]])
        outcomes[outcome] += 1
        idx.index_document(lv, r["document_id"])
    after = idx.counts()
    ids_after = sorted(idx.ids("l2", "fragment_id"))
    emb = idx.embedder.take_usage()
    out = {"write_l1_outcomes": dict(outcomes), "es_counts_before": before, "es_counts_after": after,
           "l2_ids_identical": ids_before == ids_after, "embedding_api_calls": emb["embed_calls"],
           "embedding_cache_hits": emb["cache_hits"],
           "verdict": "PASS" if before == after and ids_before == ids_after and set(outcomes) == {"unchanged"} else "FAIL"}
    text = json.dumps(out, indent=2)
    (ROOT / "traces" / "reindex_idempotency.txt").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
