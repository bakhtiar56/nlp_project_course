# Final report — ingest-initial

- Status: **completed**
- Goal: Organize and ingest every file in 'input' into the L0/L1/L2 corpus and Elasticsearch. Use topic folders by technical subject: storage (storage engines, logs, file formats), checkpointing (checkpoints, snapshots, recovery), search (information retrieval, indexing, Elasticsearch), distributed (consensus, replication, RPC), ml (models, NLP, agents); keep projects, meetings and instructions folders for project documents, meeting notes and how-to guides.
- Constraints:
  - Classify by content; never delete files.
  - Every non-empty document gets L1 (summary + sections) and indexed L2.

## Overview

### Ingestion report

## Ingestion Complete (Verified After Restart)

All 43 non-empty documents from `input/` have been organized into topic folders under `data/` and fully indexed in Elasticsearch:

| Folder | Count |
|--------|-------|
| storage | 7 |
| search | 11 |
| checkpointing | 5 |
| distributed | 5 |
| ml | 5 |
| meetings | 4 |
| projects | 5 |
| instructions | 1 |

**Elasticsearch:** l0=43, l1=43, l2=316 — all documents indexed with embeddings (NVIDIA nemotron-3.5-embed-1b, 2048 dims), no errors, no pending sync.

**Verification:**
- `ingest_status`: source folder empty, 43/44 done (1 empty skipped), 0 todo
- `levels_status`: l0=43, l1=43, l2=316 confirmed in ES
- All catalog entries show `es_sync: ok`

No further action required.

## Evidence (0)

| id | kind | claim | source | page | lines |
|---|---|---|---|---|---|

## Local coverage

- data/storage/marlin_log_store.md: 0 pages, 15 lines read
- input/kestrel_ops_manual.md: 21 pages, 182 lines read

## Resource use (cumulative across runs)

| counter | used | limit |
|---|---|---|
| tokens (total) | 1617644 | 6000000 |
| model calls | 74 | 220 |
| tool calls | 266 | 1200 |
| search calls | 0 | 15 |
| HTTP requests | 0 | 60 |
| download bytes | 0 | 12000000 |

Other counters: llm_calls=74, llm_failed_calls=0, llm_input_tokens=1409870, llm_output_tokens=87549, compaction_calls=15, compaction_input_tokens=103298, compaction_output_tokens=16927, compactions=7, tool_calls=266, tool_calls_refused=0, search_calls=0, search_cache_hits=0, http_requests=0, http_retries=0, http_redirects=0, download_bytes=0, fetch_cache_hits=0, offloaded_outputs=4, peak_input_tokens=30870, wall_seconds=1287.35, embed_calls=0, embed_tokens=0, search_rounds=0, subtasks_started=0, reads_since_progress=0
