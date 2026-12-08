# Partial report — ingest-initial

- Status: **paused** — pause requested by user; in-flight call cancelled
- Goal: Organize and ingest every file in 'input' into the L0/L1/L2 corpus and Elasticsearch. Use topic folders by technical subject: storage (storage engines, logs, file formats), checkpointing (checkpoints, snapshots, recovery), search (information retrieval, indexing, Elasticsearch), distributed (consensus, replication, RPC), ml (models, NLP, agents); keep projects, meetings and instructions folders for project documents, meeting notes and how-to guides.
- Constraints:
  - Classify by content; never delete files.
  - Every non-empty document gets L1 (summary + sections) and indexed L2.

## Overview

_(no overview sections written yet)_

## Evidence (0)

| id | kind | claim | source | page | lines |
|---|---|---|---|---|---|

## Local coverage

- data/storage/marlin_log_store.md: 0 pages, 15 lines read

## Resource use (cumulative across runs)

| counter | used | limit |
|---|---|---|
| tokens (total) | 455859 | 6000000 |
| model calls | 25 | 220 |
| tool calls | 94 | 1200 |
| search calls | 0 | 15 |
| HTTP requests | 0 | 60 |
| download bytes | 0 | 12000000 |

Other counters: llm_calls=25, llm_failed_calls=0, llm_input_tokens=395927, llm_output_tokens=32710, compaction_calls=4, compaction_input_tokens=24618, compaction_output_tokens=2604, compactions=2, tool_calls=94, tool_calls_refused=0, search_calls=0, search_cache_hits=0, http_requests=0, http_retries=0, http_redirects=0, download_bytes=0, fetch_cache_hits=0, offloaded_outputs=3, peak_input_tokens=28212, wall_seconds=491.6, embed_calls=0, embed_tokens=0, search_rounds=0, subtasks_started=0, reads_since_progress=0
