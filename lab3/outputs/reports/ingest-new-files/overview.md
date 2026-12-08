# Overview — ingest-new-files

**Goal:** Organize and ingest every file in 'new_files' into the L0/L1/L2 corpus and Elasticsearch. Organize by technical topic, reusing existing data/ folders.

## Ingestion report

## Ingestion Report: new_files → corpus

### Files organized (4 total)

| Source file | Destination | Topic folder | document_id |
|---|---|---|---|
| new_files/checkpoint_postmortem_2026-11.md | data/checkpointing/checkpoint_postmortem_2026-11.md | checkpointing | doc-fa60f02bad |
| new_files/lecture07_query_processing.md | data/search/lecture07_query_processing.md | search | doc-5c280cfcbe |
| new_files/lecture08_vector_search.md | data/search/lecture08_vector_search.md | search | doc-88f8ab4532 |
| new_files/meeting_2026-11-13_retro.md | data/meetings/meeting_2026-11-13_retro.md | meetings | doc-86e845f2dd |

### Classification decisions
- **checkpoint_postmortem_2026-11.md** → `data/checkpointing/`: content is entirely about checkpoint restore failure, incremental checkpoints, durable queues, SQLite backends, and error ERR-CKPT-5120. Reused existing `data/checkpointing/` folder.
- **lecture07_query_processing.md** → `data/search/`: NLP & IR lecture on query parsing, expansion, spelling correction, phrase/proximity queries. Reused existing `data/search/` folder.
- **lecture08_vector_search.md** → `data/search/`: Lecture on vector search (BM25, HNSW, dense retrieval, hybrid retrieval, evaluation). Reused existing `data/search/` folder.
- **meeting_2026-11-13_retro.md** → `data/meetings/`: Retrospective meeting notes with attendees, what went well, improvements, and actions. Reused existing `data/meetings/` folder.

### Structure decisions (examples)
1. **checkpoint_postmortem**: Sectioned by the document's own H2 headings (Overview, What is saved, Restore procedure, Consistency, Storage backends, Operations, Troubleshooting), plus a title/intro section covering lines 1-4. All 52 lines covered across 8 sections.
2. **lecture07_query_processing**: Sectioned by H2 headings (Query parsing, Query expansion, Spelling correction, Phrase and proximity queries), plus a title/header section. All 15 lines covered across 5 sections.
3. **lecture08_vector_search**: Sectioned by H2 headings (Motivation, Indexing, Query processing, Scoring, Vector retrieval, Evaluation, Practical advice), plus a title/intro section. All 51 lines covered across 8 sections.
4. **meeting_retro**: Sectioned by H2 headings (What went well, What to improve, Actions), plus a header/attendees section. All 14 lines covered across 4 sections.

### Elasticsearch indexing
All 4 documents indexed successfully: L0 (1 record each), L1 (1 record each), L2 fragments (8 + 5 + 8 + 4 = 25 total fragments). No errors. `ingest_status` confirms 0 files left in source, 0 todo documents.

### Ambiguities
None — all four files were clearly classifiable by content into existing topic folders.
