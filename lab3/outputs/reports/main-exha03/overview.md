# Overview — main-exha03

**Goal:** Check every document in the storage folder and list every limitation or drawback it mentions, with sources.

## Findings

Exhaustive traversal of all 7 documents in data/storage/ completed. All 87 L2 fragments visited across 7 documents. 57 limitation/drawback findings recorded, each with L2 evidence (document_id, fragment_id, lines).

FINDINGS BY DOCUMENT:

1. data/storage/btree_page_layout.md (doc-e506baf30d):
   - L6: Drawback — copy-on-write trees never update a page in place; snapshots cheap but increase fragmentation. (E001)
   - L17: Limitation LIM-05 — in-place page updates require a doublewrite buffer; without it a torn page can corrupt the tree. (E002)
   - L54: Drawback — sequential inserts of random UUID keys fragment leaf pages and inflate the tree by about 40%. (E003)

2. data/storage/heron_wal_benchmark.md (doc-94bb99dde6):
   - L9: Drawback — copy-on-write trees never update a page in place; snapshots cheap but increase fragmentation. (E004)
   - L15: Limitation LIM-11 — group commit adds up to 3 ms latency at low load because the writer waits for a batch. (E005)

3. data/storage/kestrel_kv_architecture.md (doc-818e689eef):
   - L6: Drawback — copy-on-write trees never update a page in place; snapshots cheap but increase fragmentation. (E006)
   - L19: Limitation LIM-02 — range scans over more than 10,000 keys cannot use bloom filters and fall back to full file iteration. (E007)
   - L28: Limitation LIM-01 — size-tiered compaction temporarily needs up to twice the live data size in free disk space during a full compaction. (E008)

4. data/storage/kestrel_ops_manual.md (doc-d388254069):
   - Multiple lines (21, 26, 41, 85, 116, 125, 145, 185, 209, 225, 250, 269, 275, 302, 317, 325, 350, 376, 390, 418, 441, 466, 478): Drawback — copy-on-write trees never update a page in place; snapshots cheap but increase fragmentation. (E009–E011, E013–E017, E019–E025, E026–E031, E033, E035)
   - L60: Limitation LIM-12 — the compaction scheduler ignores per-tenant quotas. (E012)
   - L193: Limitation LIM-13 — online schema changes are not supported for tables with secondary indexes. (E018)
   - L411: Limitation — the cache warmer only loads the first level, so cold reads stay slow for hours after a restart. (E032)
   - L475: Known limitation LIM-15 — the repair command cannot run while a compaction is in progress on the same table. (E034)

5. data/storage/lsm_tuning_guide.txt (doc-1943f6eed8):
   - Multiple lines: Drawback — copy-on-write trees never update a page in place; snapshots cheap but increase fragmentation. (E036–E046, including LIM-06 and LIM-07)

6. data/storage/marlin_log_store.md (doc-283b77b79a):
   - Multiple lines (34, 41, 50): Drawback — copy-on-write trees never update a page in place; snapshots cheap but increase fragmentation. (E047–E049)
   - L53: Known limitation LIM-03 — Marlin cannot recover a segment whose header checksum is corrupted; the segment must be restored from a replica. (E050)
   - L61: Known limitation LIM-04 — segment files larger than 2 GiB are rejected on 32-bit builds. (E051)

7. data/storage/osprey_columnar_format.md (doc-97efd4def5):
   - Multiple lines (9, 15, 50, 56): Drawback — copy-on-write trees never update a page in place; snapshots cheap but increase fragmentation. (E052, E053, E056, E057)
   - L26: Known limitation LIM-08 — Osprey files cannot be appended to; every batch produces a new file. (E054)
   - L38: Known limitation LIM-09 — dictionary encoding is disabled for columns with more than 65,536 distinct values. (E055)

COVERAGE: 7/7 documents complete, 87/87 fragments visited, 0 pending. No support missing — every finding cites L2 evidence.
