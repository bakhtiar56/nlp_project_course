# Overview — main-deep02

**Goal:** Extract all limitations, drawbacks, and constraints from the 7 storage documents in the data/storage folder. For each document, list: document_id, path, title, and each limitation with its exact quote and source citation (fragment_id and line numbers). The 7 documents are: btree_page_layout.md, heron_wal_benchmark.md, kestrel_kv_architecture.md, kestrel_ops_manual.md, lsm_tuning_guide.txt, marlin_log_store.md, osprey_columnar_format.md. Look for LIM-xxx identifiers and prose descriptions of limitations.

## Answer

Extracted all limitations, drawbacks, and constraints from the 7 storage documents in data/storage. A total of 16 limitations were found across all 7 documents, each with an exact L2 quote and source citation (fragment_id and line numbers). Every document contains at least one limitation.

## Summary by Document

### 1. btree_page_layout.md (doc-e506baf30d) — "Lecture: B-tree page layout"
| # | Limitation ID | Exact Quote | Citation |
|---|---|---|---|
| 1 | LIM-05 | "Known limitation (LIM-05): in-place page updates require a doublewrite buffer; without it a torn page can corrupt the tree." | doc-e506baf30d#f003 L17-17 (E001) |
| 2 | (drawback, no LIM id) | "One drawback worth noting is that sequential inserts of random UUID keys fragment the leaf pages and inflate the tree by about forty percent." | doc-e506baf30d#f009 L54-54 (E002) |

### 2. heron_wal_benchmark.md (doc-94bb99dde6) — "WAL benchmark for Project Heron"
| # | Limitation ID | Exact Quote | Citation |
|---|---|---|---|
| 1 | LIM-11 | "Known limitation (LIM-11): group commit adds up to 3 ms latency at low load because the writer waits for a batch." | doc-94bb99dde6#f003 L15-15 (E003) |

### 3. kestrel_kv_architecture.md (doc-818e689eef) — "Kestrel KV: architecture notes"
| # | Limitation ID | Exact Quote | Citation |
|---|---|---|---|
| 1 | LIM-01 | "Known limitation (LIM-01): Kestrel KV uses size-tiered compaction, so a full compaction temporarily needs up to twice the live data size in free disk space." | doc-818e689eef#f005 L28-28 (E005) |
| 2 | LIM-02 | "Known limitation (LIM-02): range scans over more than 10,000 keys cannot use the bloom filters and fall back to full file iteration." | doc-818e689eef#f004 L19-19 (E004) |

### 4. kestrel_ops_manual.md (doc-d388254069) — "Kestrel KV Operations Manual"
| # | Limitation ID | Exact Quote | Citation |
|---|---|---|---|
| 1 | LIM-12 | "Known limitation (LIM-12): the compaction scheduler ignores per-tenant quotas." | doc-d388254069#f005 L60-60 (E006) |
| 2 | LIM-13 | "Known limitation (LIM-13): online schema changes are not supported for tables with secondary indexes." | doc-d388254069#f013 L193-193 (E007) |
| 3 | LIM-14 | "Known limitation (LIM-14): snapshot export throughput is capped at one stream per node." | doc-d388254069#f022 L344-344 (E008) |
| 4 | LIM-15 | "Known limitation (LIM-15): the repair command cannot run while a compaction is in progress on the same table." | doc-d388254069#f030 L478-478 (E009) |
| 5 | LIM-16 | "Known limitation (LIM-16): encryption at rest does not cover the write-ahead log." | doc-d388254069#f032 L519-519 (E010) |

### 5. lsm_tuning_guide.txt (doc-1943f6eed8) — "LSM Tuning Guide"
| # | Limitation ID | Exact Quote | Citation |
|---|---|---|---|
| 1 | LIM-06 | "Known limitation (LIM-06): raising the memtable size beyond 256 MB lengthens recovery because the whole log must be replayed." | doc-1943f6eed8#f006 L36-36 (E011) |
| 2 | LIM-07 | "Known limitation (LIM-07): write stalls are reported only after 5 seconds, so short stalls are invisible in the dashboard." | doc-1943f6eed8#f007 L44-44 (E012) |

### 6. marlin_log_store.md (doc-283b77b79a) — "Marlin Log Store design"
| # | Limitation ID | Exact Quote | Citation |
|---|---|---|---|
| 1 | LIM-03 | "Known limitation (LIM-03): Marlin cannot recover a segment whose header checksum is corrupted; the segment must be restored from a replica." | doc-283b77b79a#f008 L53-53 (E013) |
| 2 | LIM-04 | "Known limitation (LIM-04): segment files larger than 2 GiB are rejected on 32-bit builds." | doc-283b77b79a#f009 L61-61 (E014) |

### 7. osprey_columnar_format.md (doc-97efd4def5) — "Osprey columnar file format"
| # | Limitation ID | Exact Quote | Citation |
|---|---|---|---|
| 1 | LIM-08 | "Known limitation (LIM-08): Osprey files cannot be appended to; every batch produces a new file." | doc-97efd4def5#f004 L26-26 (E015) |
| 2 | LIM-09 | "Known limitation (LIM-09): dictionary encoding is disabled for columns with more than 65,536 distinct values." | doc-97efd4def5#f006 L38-38 (E016) |

## Totals
- **Documents searched:** 7 of 7
- **Limitations found:** 16 (15 with LIM-xxx identifiers + 1 drawback without an identifier)
- **Documents with limitations:** All 7
- **Most limitations in one document:** kestrel_ops_manual.md (5 limitations: LIM-12 through LIM-16)
- **Evidence saved:** E001 through E016, all verified against L2 fragment text

## Open Questions
None — all 7 documents were fully searched and all limitations with LIM-xxx identifiers and prose descriptions were captured with L2 evidence.
