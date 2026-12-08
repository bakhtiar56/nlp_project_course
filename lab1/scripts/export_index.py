"""Export the teaching index and the catalog for submission / Lab 3.

    python scripts/export_index.py   ->  exports/es_excerpts.jsonl, exports/catalog.json,
                                          exports/data_layout.txt, exports/es_mapping.json
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from elasticsearch import Elasticsearch, helpers  # noqa: E402

from organizer.config import load_settings  # noqa: E402


def main() -> None:
    s = load_settings()
    out = ROOT / "exports"
    out.mkdir(exist_ok=True)
    es = Elasticsearch(s.es_url, request_timeout=20)
    rows = [h["_source"] for h in helpers.scan(es, index=s.es_index, query={"query": {"match_all": {}}})]
    rows.sort(key=lambda r: (r["current_path"], r["start_line"]))
    with open(out / "es_excerpts.jsonl", "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    mapping = es.indices.get_mapping(index=s.es_index)[s.es_index]
    (out / "es_mapping.json").write_text(json.dumps(mapping, indent=2), encoding="utf-8")
    if (s.workspace / "catalog.json").exists():
        shutil.copy2(s.workspace / "catalog.json", out / "catalog.json")
    layout = sorted(p.relative_to(s.workspace).as_posix() + f"  ({p.stat().st_size} B)"
                    for p in s.workspace.rglob("*") if p.is_file())
    (out / "data_layout.txt").write_text("\n".join(layout) + "\n", encoding="utf-8")
    print(f"exported {len(rows)} excerpts, catalog and layout to {out}")


if __name__ == "__main__":
    main()
