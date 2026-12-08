# Partial report — main-exha03

- Status: **paused** — budget: model calls 6/6 used
- Goal: Check every document in the storage folder and list every limitation or drawback it mentions, with sources.
- Constraints:
  - Work only inside the indexed corpus (L0/L1/L2 tools); never invent sources.
  - Every conclusion must cite L2 evidence (document_id, fragment_id, lines); say explicitly when support is missing.
  - L1 summaries guide navigation but are not evidence.

## Overview

_(no overview sections written yet)_

## Evidence (5)

| id | kind | claim | source | page | lines |
|---|---|---|---|---|---|
| E001 📌 | limitation | Drawback: copy-on-write trees increase fragmentation (they never update a page in place). | data/storage/btree_page_layout.md |  | 6-6 |
| E002 📌 | limitation | Limitation LIM-05: in-place page updates require a doublewrite buffer; without it a torn page can corrupt the tree. | data/storage/btree_page_layout.md |  | 17-17 |
| E003 📌 | limitation | Drawback: sequential inserts of random UUID keys fragment leaf pages and inflate the tree by about 40%. | data/storage/btree_page_layout.md |  | 54-54 |
| E004 📌 | limitation | Drawback: copy-on-write trees increase fragmentation (they never update a page in place). | data/storage/heron_wal_benchmark.md |  | 9-9 |
| E005 📌 | limitation | Limitation LIM-11: group commit adds up to 3 ms latency at low load because the writer waits for a batch. | data/storage/heron_wal_benchmark.md |  | 15-15 |

## Local coverage

- data/storage/btree_page_layout.md: 0 pages, 46 lines read
- data/storage/heron_wal_benchmark.md: 0 pages, 51 lines read
- data/storage/kestrel_kv_architecture.md: 0 pages, 35 lines read

## Resource use (cumulative across runs)

| counter | used | limit |
|---|---|---|
| tokens (total) | 53224 | 2500000 |
| model calls | 6 | 6 |
| tool calls | 16 | 400 |
| search calls | 0 | 15 |
| HTTP requests | 0 | 60 |
| download bytes | 0 | 12000000 |

Other counters: llm_calls=6, llm_failed_calls=0, llm_input_tokens=51391, llm_output_tokens=1833, compaction_calls=0, compaction_input_tokens=0, compaction_output_tokens=0, compactions=0, tool_calls=16, tool_calls_refused=0, search_calls=0, search_cache_hits=0, http_requests=0, http_retries=0, http_redirects=0, download_bytes=0, fetch_cache_hits=0, offloaded_outputs=0, peak_input_tokens=14164, wall_seconds=25.67, embed_calls=0, embed_tokens=0, search_rounds=0, subtasks_started=0, reads_since_progress=0
