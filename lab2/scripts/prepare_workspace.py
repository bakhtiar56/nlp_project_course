"""Prepare the Lab 2 task root deterministically (no LLM).

    python scripts/prepare_workspace.py [--root workspace] [--keep-index]

1. Wipes <root>/{input,data,reports,.harness,catalog.json}.
2. Recreates the organized Lab 1 state: the Lab 1 fixtures are moved into the same data/<topic>/
   layout the Lab 1 agent produced, through the Lab 1 catalog (stable document_id, hashes).
3. Adds the Lab 2 corpus (fixtures/corpus/*.md, regenerated if missing) to data/search/ through
   the same catalog path, so "the documents about search in workspace/data" exist.
4. Deletes the Lab 2 Elasticsearch index (unless --keep-index).
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from organizer.catalog import Catalog  # noqa: E402
from organizer.config import load_settings  # noqa: E402
from organizer.workspace import Workspace  # noqa: E402

LAB1_LAYOUT = {
    "lecture07_query_processing.md": "courses/lecture07_query_processing.md",
    "team_beta/notes.md": "courses/team_beta_notes.md",
    "transformers_attention.md": "courses/transformers_attention.md",
    "elasticsearch_docker_guide.md": "instructions/elasticsearch_docker_guide.md",
    "setup_python_env.md": "instructions/setup_python_env.md",
    "meeting_2026-10-02_kickoff.md": "meetings/meeting_2026-10-02_kickoff.md",
    "meeting_2026-11-13_retro.md": "meetings/meeting_2026-11-13_retro.md",
    "sprint_review_2026-10-16.txt": "meetings/sprint_review_2026-10-16.txt",
    "team_alpha/notes.md": "meetings/team_alpha_notes.md",
    "chatbot_project_spec.txt": "projects/chatbot_project_spec.txt",
    "proj_semantic_search_proposal.md": "projects/proj_semantic_search_proposal.md",
    "search_note.md": "projects/search_note.md",
    "ir_ranking_bm25_notes.txt": "search/ir_ranking_bm25_notes.txt",
    "lecture03_inverted_index.md": "search/lecture03_inverted_index.md",
    "empty_placeholder.md": "unsorted/empty_placeholder.md",
    "ideas_and_todo.txt": "unsorted/ideas_and_todo.txt",
}
CORPUS = ["search_systems_handbook.md", "retrieval_claims_memo.md", "vendor_benchmark_notes.md",
          "ops_field_notes_untrusted.md"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root")
    ap.add_argument("--keep-index", action="store_true")
    a = ap.parse_args()
    s = load_settings()
    root = Path(a.root).resolve() if a.root else s.workspace
    for sub in ("input", "data", "reports", ".harness"):
        shutil.rmtree(root / sub, ignore_errors=True)
    (root / "catalog.json").unlink(missing_ok=True)
    ws = Workspace(root)
    ws.ensure_layout()
    cat = Catalog(ws)
    corpus_dir = ROOT / "fixtures" / "corpus"
    if not all((corpus_dir / c).exists() for c in CORPUS):
        subprocess.check_call([sys.executable, str(ROOT / "fixtures" / "gen_corpus.py")])
    for src_dir in (ROOT / "fixtures" / "initial_input", ROOT / "fixtures" / "new_arrivals"):
        shutil.copytree(src_dir, ws.input_dir, dirs_exist_ok=True)
    for c in CORPUS:
        shutil.copy2(corpus_dir / c, ws.input_dir / c)
    moves = dict(LAB1_LAYOUT, **{c: f"search/{c}" for c in CORPUS})
    for src_rel, dst_rel in moves.items():
        src, dst = ws.input_dir / src_rel, ws.data_dir / dst_rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        cat.register_move(f"input/{src_rel}", dst, dst_rel.split("/")[0])
    for d in sorted(ws.input_dir.glob("*"), reverse=True):
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    left = [p for p in ws.input_dir.rglob("*") if p.is_file()]
    print(f"task root {root}: {len(cat.documents())} catalog documents in data/, input left: {len(left)}")
    if not a.keep_index:
        try:
            from elasticsearch import Elasticsearch
            Elasticsearch(s.es_url, request_timeout=5).options(ignore_status=404).indices.delete(index=s.es_index)
            print(f"deleted ES index {s.es_index} (if it existed)")
        except Exception as e:  # noqa: BLE001
            print(f"note: Elasticsearch not reachable ({type(e).__name__}); index not reset")


if __name__ == "__main__":
    main()
