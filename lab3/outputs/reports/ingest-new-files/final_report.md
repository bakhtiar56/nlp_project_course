# Final report — ingest-new-files

- Status: **completed**
- Goal: Organize and ingest every file in 'new_files' into the L0/L1/L2 corpus and Elasticsearch. Organize by technical topic, reusing existing data/ folders.
- Constraints:
  - Classify by content; never delete files.
  - Every non-empty document gets L1 (summary + sections) and indexed L2.

## Overview

### Ingestion report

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

## Evidence (0)

| id | kind | claim | source | page | lines |
|---|---|---|---|---|---|

## Local coverage

- none

## Resource use (cumulative across runs)

| counter | used | limit |
|---|---|---|
| tokens (total) | 127281 | 6000000 |
| model calls | 10 | 220 |
| tool calls | 30 | 1200 |
| search calls | 0 | 15 |
| HTTP requests | 0 | 60 |
| download bytes | 0 | 12000000 |

Other counters: llm_calls=10, llm_failed_calls=0, llm_input_tokens=118192, llm_output_tokens=9089, compaction_calls=0, compaction_input_tokens=0, compaction_output_tokens=0, compactions=0, tool_calls=30, tool_calls_refused=0, search_calls=0, search_cache_hits=0, http_requests=0, http_retries=0, http_redirects=0, download_bytes=0, fetch_cache_hits=0, offloaded_outputs=0, peak_input_tokens=18445, wall_seconds=0, embed_calls=0, embed_tokens=0, search_rounds=0, subtasks_started=0, reads_since_progress=0
