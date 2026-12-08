"""Reset the workspace to the initial fixture state (reproducible starting point).

    python scripts/reset_workspace.py            # reset files + catalog, delete the teaching ES index
    python scripts/reset_workspace.py --keep-index

Copies fixtures/initial_input -> workspace/input, empties workspace/data, removes
workspace/catalog.json. The two "new arrival" files stay in fixtures/new_arrivals until the
user copies them into workspace/input during a session.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from organizer.config import load_settings  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep-index", action="store_true")
    args = ap.parse_args()
    s = load_settings()
    ws = s.workspace
    for sub in ("input", "data"):
        shutil.rmtree(ws / sub, ignore_errors=True)
    (ws / "catalog.json").unlink(missing_ok=True)
    shutil.copytree(ROOT / "fixtures" / "initial_input", ws / "input")
    (ws / "data").mkdir(parents=True, exist_ok=True)
    n = sum(1 for p in (ws / "input").rglob("*") if p.is_file())
    print(f"workspace reset: {n} files in {ws / 'input'}, data/ empty, catalog removed")
    if not args.keep_index:
        from elasticsearch import Elasticsearch
        try:
            es = Elasticsearch(s.es_url, request_timeout=10)
            es.options(ignore_status=404).indices.delete(index=s.es_index)
            print(f"deleted Elasticsearch index {s.es_index} (if it existed)")
        except Exception as e:  # noqa: BLE001
            print(f"WARNING: could not reach Elasticsearch at {s.es_url}: {e}")


if __name__ == "__main__":
    main()
