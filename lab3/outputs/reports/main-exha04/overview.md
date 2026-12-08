# Overview — main-exha04

**Goal:** Check every document in the data/storage/ folder and list every limitation or drawback it mentions, with exact quotes, line numbers, and source citations (document_id, fragment_id, lines). Report coverage: how many documents, how many fragments, how many findings, and confirm nothing was missed.

## Findings

## Exhaustive Limitation/Drawback Report — data/storage/

### Coverage
- **Documents enumerated:** 7 (all in data/storage/)
- **Fragments visited:** 87 / 87 (100%, done=true)
- **Findings recorded:** 17 (all kind=limitation)
- **Nothing missed:** every fragment in scope was read via scope_next; no unvisited fragments remain.

### Complete Findings List (with exact quotes, line numbers, and source citations)

| # | Document | Fragment | Lines | Quote | Finding |
|---|----------|----------|-------|-------|---------|
| E001 | btree_page_layout.md | doc-e506baf30d#f003 | 17-17 | "Known limitation (LIM-05): in-place page updates require a doublewrite buffer; without it a torn page can corrupt the tree." | In-place page updates require a doublewrite buffer; without it a torn page can corrupt the tree. |
| E002 | btree_page_layout.md | doc-e506baf30d#f009 | 54-54 | "One drawback worth noting is that sequential inserts of random UUID keys fragment the leaf pages and inflate the tree by about forty percent." | Sequential inserts of random UUID keys fragment leaf pages and inflate the tree by ~40%. |
| E003 | heron_wal_benchmark.md | doc-94bb99dde6#f003 | 15-15 | "Known limitation (LIM-11): group commit adds up to 3 ms latency at low load because the writer waits for a batch." | Group commit adds up to 3 ms latency at low load because the writer waits for a batch. |
| E004 | kestrel_kv_architecture.md | doc-818e689eef#f004 | 19-19 | "Known limitation (LIM-02): range scans over more than 10,000 keys cannot use the bloom filters and fall back to full file iteration." | Range scans over >10,000 keys cannot use bloom filters and fall back to full file iteration. |
| E005 | kestrel_kv_architecture.md | doc-818e689eef#f005 | 28-28 | "Known limitation (LIM-01): Kestrel KV uses size-tiered compaction, so a full compaction temporarily needs up to twice the live data size in free disk space." | Full compaction temporarily needs up to 2x live data size in free disk space. |
| E006 | kestrel_ops_manual.md | doc-d388254069#f005 | p.7 L60-60 | "Known limitation (LIM-12): the compaction scheduler ignores per-tenant quotas." | Compaction scheduler ignores per-tenant quotas. |
| E007 | kestrel_ops_manual.md | doc-d388254069#f013 | p.23 L193-193 | "Known limitation (LIM-13): online schema changes are not supported for tables with secondary indexes." | Online schema changes not supported for tables with secondary indexes. |
| E008 | kestrel_ops_manual.md | doc-d388254069#f022 | p.41 L344-344 | "Known limitation (LIM-14): snapshot export throughput is capped at one stream per node." | Snapshot export throughput capped at one stream per node. |
| E009 | kestrel_ops_manual.md | doc-d388254069#f026 | p.49 L411-411 | "Be aware that the cache warmer only loads the first level, so cold reads stay slow for hours after a restart." | Cache warmer only loads the first level; cold reads stay slow for hours after restart. |
| E010 | kestrel_ops_manual.md | doc-d388254069#f030 | p.57 L478-478 | "Known limitation (LIM-15): the repair command cannot run while a compaction is in progress on the same table." | Repair command cannot run while compaction is in progress on the same table. |
| E011 | kestrel_ops_manual.md | doc-d388254069#f032 | p.61 L519-519 | "Known limitation (LIM-16): encryption at rest does not cover the write-ahead log." | Encryption at rest does not cover the write-ahead log. |
| E012 | lsm_tuning_guide.txt | doc-1943f6eed8#f006 | 36-36 | "Known limitation (LIM-06): raising the memtable size beyond 256 MB lengthens recovery because the whole log must be replayed." | Raising memtable size beyond 256 MB lengthens recovery because the whole log must be replayed. |
| E013 | lsm_tuning_guide.txt | doc-1943f6eed8#f007 | 44-44 | "Known limitation (LIM-07): write stalls are reported only after 5 seconds, so short stalls are invisible in the dashboard." | Write stalls reported only after 5 seconds; short stalls invisible in dashboard. |
| E014 | marlin_log_store.md | doc-283b77b79a#f008 | 53-53 | "Known limitation (LIM-03): Marlin cannot recover a segment whose header checksum is corrupted; the segment must be restored from a replica." | Marlin cannot recover a segment with corrupted header checksum; must restore from replica. |
| E015 | marlin_log_store.md | doc-283b77b79a#f009 | 61-61 | "Known limitation (LIM-04): segment files larger than 2 GiB are rejected on 32-bit builds." | Marlin segment files >2 GiB rejected on 32-bit builds. |
| E016 | osprey_columnar_format.md | doc-97efd4def5#f004 | 26-26 | "Known limitation (LIM-08): Osprey files cannot be appended to; every batch produces a new file." | Osprey files cannot be appended to; every batch produces a new file. |
| E017 | osprey_columnar_format.md | doc-97efd4def5#f006 | 38-38 | "Known limitation (LIM-09): dictionary encoding is disabled for columns with more than 65,536 distinct values." | Osprey dictionary encoding disabled for columns with >65,536 distinct values. |

### Documents with no limitations found
None — every document in data/storage/ contained at least one limitation or drawback mention.

### Confirmation
All 87 fragments across all 7 documents were read exhaustively via scope_next. All 17 limitation/drawback quotes were verified against L2 source text and recorded with record_finding. No sources were invented; every conclusion cites L2 evidence (document_id, fragment_id, lines).
