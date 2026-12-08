"""Consistency checks for the organized collection, catalog and Elasticsearch index.

    python scripts/verify_lab.py [--expect-new-arrivals]

Checks
  1. No file loss / content change: every fixture file's bytes exist somewhere in the workspace
     exactly once (matched by sha256), and nothing is left behind accidentally.
  2. Catalog <-> disk: every catalog current_path exists with the recorded hash; every file in
     data/ (except folder READMEs) is in the catalog; document_ids are unique UUIDs.
  3. Elasticsearch <-> catalog/disk: every excerpt's document_id exists in the catalog, its
     current_path equals the catalog path, its text equals the source lines, its content_hash
     matches; excerpt ids are unique; indexed docs have >= 1 excerpt; no pending sync left.
Exit code 0 when all checks pass.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from organizer.config import load_settings  # noqa: E402

failures: list[str] = []
passes: list[str] = []


def check(cond: bool, msg: str) -> None:
    (passes if cond else failures).append(msg)


def h(b: bytes) -> str:
    return "sha256:" + hashlib.sha256(b).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--expect-new-arrivals", action="store_true",
                    help="also require the two fixtures/new_arrivals files to be organized")
    args = ap.parse_args()
    s = load_settings()
    ws = s.workspace

    # 1. file preservation
    fixtures = [p for p in (ROOT / "fixtures" / "initial_input").rglob("*") if p.is_file()]
    if args.expect_new_arrivals:
        fixtures += [p for p in (ROOT / "fixtures" / "new_arrivals").rglob("*") if p.is_file()]
    ws_files = [p for p in ws.rglob("*") if p.is_file() and p.name != "catalog.json"]
    ws_hashes = Counter(h(p.read_bytes()) for p in ws_files)
    for f in fixtures:
        fh = h(f.read_bytes())
        check(ws_hashes[fh] >= 1, f"fixture {f.name} present with identical bytes")
        check(ws_hashes[fh] == 1, f"fixture {f.name} not duplicated (found {ws_hashes[fh]})")
    left = [p.relative_to(ws).as_posix() for p in (ws / "input").rglob("*") if p.is_file()]
    check(not left, f"input/ is empty after organizing (left: {left})")

    # 2. catalog vs disk
    cat = json.loads((ws / "catalog.json").read_text(encoding="utf-8"))
    docs = cat["documents"]
    ids = [d["document_id"] for d in docs]
    check(len(ids) == len(set(ids)), "document_ids are unique")
    for d in docs:
        try:
            uuid.UUID(d["document_id"])
            ok_uuid = True
        except ValueError:
            ok_uuid = False
        check(ok_uuid, f"{d['current_path']}: document_id is a UUID")
        p = ws / d["current_path"]
        check(p.is_file(), f"{d['current_path']}: exists on disk")
        if p.is_file():
            check(h(p.read_bytes()) == d["content_hash"], f"{d['current_path']}: hash matches catalog")
        check(d["current_path"].startswith("data/"), f"{d['current_path']}: lives under data/")
        for k in ("original_path", "title", "category", "indexing_status"):
            check(k in d, f"{d['current_path']}: has field {k}")
        if d.get("size_bytes") == 0:
            check(d["indexing_status"] == "skipped_empty" and d.get("notes"),
                  f"{d['current_path']}: empty file kept with explanation, not indexed")
    cat_paths = {d["current_path"] for d in docs}
    for p in (ws / "data").rglob("*"):
        if p.is_file() and p.name.lower() != "readme.md":
            check(p.relative_to(ws).as_posix() in cat_paths, f"{p.relative_to(ws).as_posix()}: in catalog")
    cats = {d["category"] for d in docs}
    check(len(cats) >= 3, f">= 3 topic folders ({sorted(cats)})")

    # 3. Elasticsearch
    try:
        from elasticsearch import Elasticsearch, helpers
        es = Elasticsearch(s.es_url, request_timeout=10)
        rows = [hit["_source"] | {"_id": hit["_id"]}
                for hit in helpers.scan(es, index=s.es_index, query={"query": {"match_all": {}}})]
    except Exception as e:  # noqa: BLE001
        failures.append(f"Elasticsearch unreachable/index missing: {e}")
        rows = []
    by_id = {d["document_id"]: d for d in docs}
    eids = Counter(r["excerpt_id"] for r in rows)
    check(all(c == 1 for c in eids.values()), "excerpt_ids unique in index")
    for r in rows:
        tag = f"excerpt {r['excerpt_id'][:8]} ({r['current_path']}:{r['start_line']}-{r['end_line']})"
        d = by_id.get(r["document_id"])
        check(d is not None, f"{tag}: document_id in catalog")
        if not d:
            continue
        check(r["current_path"] == d["current_path"], f"{tag}: current_path matches catalog")
        check(r["category"] == d["category"], f"{tag}: category matches catalog ({r['category']} vs {d['category']})")
        p = ws / r["current_path"]
        if p.is_file():
            lines = p.read_text(encoding="utf-8").splitlines()
            check("\n".join(lines[r["start_line"] - 1:r["end_line"]]) == r["text"], f"{tag}: text equals source lines")
            check(h(p.read_bytes()) == r["content_hash"], f"{tag}: content_hash matches file")
        else:
            check(False, f"{tag}: source file exists")
    per_doc = Counter(r["document_id"] for r in rows)
    indexed = [d for d in docs if d["indexing_status"] == "indexed"]
    for d in indexed:
        check(per_doc[d["document_id"]] >= 1, f"{d['current_path']}: indexed doc has excerpts")
        check(per_doc[d["document_id"]] == d.get("excerpt_count", per_doc[d["document_id"]]),
              f"{d['current_path']}: catalog excerpt_count == ES count ({per_doc[d['document_id']]})")
    check(len(indexed) >= 3, f">= 3 indexed documents ({len(indexed)})")
    pending = [d["current_path"] for d in docs if d.get("es_sync") == "pending"]
    check(not pending, f"no pending ES path sync ({pending})")

    print(f"PASS {len(passes)}  FAIL {len(failures)}")
    for f in failures:
        print("  FAIL:", f)
    print(f"catalog: {len(docs)} docs, categories {sorted(cats)}; index: {len(rows)} excerpts, "
          f"{len(per_doc)} documents")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
