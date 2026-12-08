# Corpus topic report - topic-report-2026-12-04T14:30:00Z

- **Status:** COMPLETE
- **Run id:** `topic-report-2026-12-04T14:30:00Z` (Temporal workflow `topic-report-2026-12-04T14:30:00Z`, scheduled for 2026-12-04T14:30:00+00:00)
- **Corpus snapshot:** 17 documents frozen from L0 at 2026-12-04T14:30:00+00:00 (folder `_reports` excluded); L1 read for 17/17
- **Analysis task:** harness task `topics-topic-report-2026-12-04T143000Z` (1 process run(s), 9 model calls, 104,244 tokens, finished 2026-12-04T14:30:44+00:00)

## Summary

The frozen corpus of 17 documents was grouped into 5 topics: Checkpointing & recovery (4 docs on agent checkpointing, retention, idempotent side effects, durable queues, ERR-CKPT errors), Distributed consensus & replication (2 docs on quorum replication, Raft, two-phase commit, leader election), Machine learning & NLP (3 docs on GPU energy measurement, tokenization, transformers, self-attention), Information retrieval & search (5 docs on inverted indexes, BM25, HNSW, hybrid retrieval, query processing), and Storage engines & LSM trees (3 docs on Kestrel KV, LSM tuning, Marlin log store, compaction, tombstones). Each topic was confirmed with exact L2 quotes from representative fragments. No documents are unassigned.

## Topics

### 1. Checkpointing & recovery

`checkpointing-recovery` - Documents about checkpointing long-running agents: snapshot schema versions, incremental deltas, retention policies, atomic writes, coordinated vs uncoordinated checkpoints, SQLite/networked storage backends, recovery procedures that replay message history and reattach pending tool calls, idempotent side effects, durable queues, and error codes like ERR-CKPT-5120 and ERR-CKPT-4471.

Documents (4):
- `doc-09724d9b05` [Checkpoint troubleshooting guide](../checkpointing/checkpoint_troubleshooting.md) - `data/checkpointing/checkpoint_troubleshooting.md`
- `doc-374f344911` [Lecture: checkpointing long-running agents](../checkpointing/agent_checkpointing_lecture.md) - `data/checkpointing/agent_checkpointing_lecture.md`
- `doc-f793542439` [Tern snapshot library](../checkpointing/tern_snapshot_library.md) - `data/checkpointing/tern_snapshot_library.md`
- `doc-fa60f02bad` [Postmortem: checkpoint restore failure (November 2026)](../checkpointing/checkpoint_postmortem_2026-11.md) - `data/checkpointing/checkpoint_postmortem_2026-11.md`

Evidence (L2):
> A checkpoint captures enough state to restart a computation without repeating completed work. Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts. Retention policies keep the last 4 checkpoints per thread and archive older ones. Restoring a checkpoint replays the saved message history and reattaches pending tool calls. Idempotent side effects allow a restarted worker to repeat the last action safely.  
> - `doc-374f344911` `doc-374f344911#f002` lines 13-15 (data/checkpointing/agent_checkpointing_lecture.md)

### 2. Distributed consensus & replication

`distributed-consensus` - Documents about quorum replication and Raft consensus: two-phase commit, hinted handoff, heartbeats, log compaction, membership changes, vector clocks, idempotency keys, linearizable reads, quorum reads and writes (R + W > N), replicated logs, network partitions, and leader election.

Documents (2):
- `doc-5e531cfb51` [Lecture: Raft consensus](../distributed/raft_consensus_lecture.md) - `data/distributed/raft_consensus_lecture.md`
- `doc-a0b417026f` [Quorum replication notes](../distributed/quorum_replication_notes.md) - `data/distributed/quorum_replication_notes.md`

Evidence (L2):
> Membership changes are applied in two phases to avoid two disjoint majorities. Two-phase commit blocks if the coordinator fails after the prepare phase. A replicated log is agreed on by a majority of nodes before an entry is considered committed. Idempotency keys let a server recognise a retried request and return the original result. Network partitions can leave a minority side that is unable to make progress. Heartbeats from the leader reset the election timers on the followers.  
> - `doc-a0b417026f` `doc-a0b417026f#f003` lines 13-15 (data/distributed/quorum_replication_notes.md)

### 3. Machine learning & NLP

`ml-nlp` - Documents about ML/NLP systems: GPU cluster energy measurement (NVML, PUE, power capping, carbon-aware scheduling), tokenization, subword tokenization, self-attention, transformer blocks, context windows, embeddings, learning-rate warmup, beam search, fine-tuning, RAG, prompt templates, held-out evaluation, scaled dot-product attention, multi-head attention, positional embeddings, RoPE, O(n^2) complexity.

Documents (3):
- `doc-32642b59af` [GPU cluster energy efficiency: measurement and scheduling](../ml/gpu_cluster_energy_efficiency.md) - `data/ml/gpu_cluster_energy_efficiency.md`
- `doc-476440a9fb` [Course notes: Transformers and self-attention](../ml/transformers_attention.md) - `data/ml/transformers_attention.md`
- `doc-7007096229` [Lecture 9: tokenization](../ml/lecture09_tokenization.md) - `data/ml/lecture09_tokenization.md`

Evidence (L2):
> Power is sampled from the accelerator's on-board sensor (NVML) every 100 ms and integrated to joules. Node-level meters also count CPUs, memory, fans and power-supply losses, so they read 20-35 % higher than the sum of GPU sensors. Report energy per training step and per 1,000 generated tokens, not only peak watts. Power usage effectiveness (PUE) divides total facility energy by IT energy; a PUE of 1.2 means 20 % overhead for cooling and power distribution.  
> - `doc-32642b59af` `doc-32642b59af#f002` lines 7-11 (data/ml/gpu_cluster_energy_efficiency.md)

### 4. Information retrieval & search

`information-retrieval` - Documents about information retrieval and search: inverted indexes, postings lists, boolean retrieval, BM25 scoring with length normalization, analyzers, tokenization, normalization, query expansion, synonym lists, pseudo-relevance feedback, spelling correction, phrase and proximity queries, positional postings, slop parameter, HNSW approximate nearest neighbour graphs, dense retrieval with cosine similarity, hybrid retrieval with reciprocal rank fusion, chunking, highlighting, pagination with search-after cursors, navigational indexes, evaluation with judged queries and precision at k.

Documents (5):
- `doc-2946594d8e` [Elasticsearch mapping cheat sheet](../search/es_mapping_cheatsheet.md) - `data/search/es_mapping_cheatsheet.md`
- `doc-598242cc5e` [NLP & IR Course - Lecture 3: The Inverted Index](../search/lecture03_inverted_index.md) - `data/search/lecture03_inverted_index.md`
- `doc-5c280cfcbe` [NLP & IR Course - Lecture 7: Query processing](../search/lecture07_query_processing.md) - `data/search/lecture07_query_processing.md`
- `doc-9c8604b4b6` [Lecture 5: BM25 deep dive](../search/lecture05_bm25_deep_dive.md) - `data/search/lecture05_bm25_deep_dive.md`
- `doc-d778716962` [RFC-0042: hybrid search for the course portal](../search/hybrid_search_design_rfc.md) - `data/search/hybrid_search_design_rfc.md`

Evidence (L2):
> BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.  
> - `doc-2946594d8e` `doc-2946594d8e#f002` lines 15-15 (data/search/es_mapping_cheatsheet.md)

### 5. Storage engines & LSM trees

`storage-engines` - Documents about log-structured storage engines: Kestrel KV copy-on-write trees, page caches, write-ahead log, memory table, immutable sorted files with sparse indexes and bloom filters, tombstones, size-tiered compaction with level size multiplier, write amplification, read amplification, manifest file, checksums, bulk loading, LSM tree memtable flushes, compaction merging overlapping files and dropping tombstones, Marlin log store journal and fsync durability, configuration knobs like memtable size and fsync cadence, monitoring counters, failure handling, known limitations LIM-01 and LIM-02.

Documents (3):
- `doc-1943f6eed8` [LSM Tuning Guide](../storage/lsm_tuning_guide.txt) - `data/storage/lsm_tuning_guide.txt`
- `doc-283b77b79a` [Marlin Log Store design](../storage/marlin_log_store.md) - `data/storage/marlin_log_store.md`
- `doc-818e689eef` [Kestrel KV: architecture notes](../storage/kestrel_kv_architecture.md) - `data/storage/kestrel_kv_architecture.md`

Evidence (L2):
> The write path appends every mutation to the log before it is applied to the memory table. Range scans merge iterators from the memory table and from every level that overlaps the requested key range. Deletes are written as tombstones, so a deleted key still occupies space until compaction removes it. Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file. Operators tune the level size multiplier; the default of 12 trades read cost against compaction work. Kestrel KV keeps recent writes in an in-memory table and flushes it to an immutab  
> - `doc-818e689eef` `doc-818e689eef#f002` lines 11-13 (data/storage/kestrel_kv_architecture.md)

## Not covered

Every document in the snapshot was read (L1) and assigned to a topic.

## Coverage

| document_id | path | L1 read | topics |
|---|---|---|---|
| `doc-374f344911` | data/checkpointing/agent_checkpointing_lecture.md | yes | checkpointing-recovery |
| `doc-fa60f02bad` | data/checkpointing/checkpoint_postmortem_2026-11.md | yes | checkpointing-recovery |
| `doc-09724d9b05` | data/checkpointing/checkpoint_troubleshooting.md | yes | checkpointing-recovery |
| `doc-f793542439` | data/checkpointing/tern_snapshot_library.md | yes | checkpointing-recovery |
| `doc-a0b417026f` | data/distributed/quorum_replication_notes.md | yes | distributed-consensus |
| `doc-5e531cfb51` | data/distributed/raft_consensus_lecture.md | yes | distributed-consensus |
| `doc-32642b59af` | data/ml/gpu_cluster_energy_efficiency.md | yes | ml-nlp |
| `doc-7007096229` | data/ml/lecture09_tokenization.md | yes | ml-nlp |
| `doc-476440a9fb` | data/ml/transformers_attention.md | yes | ml-nlp |
| `doc-2946594d8e` | data/search/es_mapping_cheatsheet.md | yes | information-retrieval |
| `doc-d778716962` | data/search/hybrid_search_design_rfc.md | yes | information-retrieval |
| `doc-598242cc5e` | data/search/lecture03_inverted_index.md | yes | information-retrieval |
| `doc-9c8604b4b6` | data/search/lecture05_bm25_deep_dive.md | yes | information-retrieval |
| `doc-5c280cfcbe` | data/search/lecture07_query_processing.md | yes | information-retrieval |
| `doc-818e689eef` | data/storage/kestrel_kv_architecture.md | yes | storage-engines |
| `doc-1943f6eed8` | data/storage/lsm_tuning_guide.txt | yes | storage-engines |
| `doc-283b77b79a` | data/storage/marlin_log_store.md | yes | storage-engines |
