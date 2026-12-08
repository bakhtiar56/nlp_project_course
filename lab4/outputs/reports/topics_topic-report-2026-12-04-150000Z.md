# Corpus topic report - topic-report-2026-12-04T15:00:00Z

- **Status:** COMPLETE
- **Run id:** `topic-report-2026-12-04T15:00:00Z` (Temporal workflow `topic-report-2026-12-04T15:00:00Z`, scheduled for 2026-12-04T15:00:00+00:00)
- **Corpus snapshot:** 17 documents frozen from L0 at 2026-12-04T15:00:01+00:00 (folder `_reports` excluded); L1 read for 17/17
- **Analysis task:** harness task `topics-topic-report-2026-12-04T150000Z` (1 process run(s), 9 model calls, 122,804 tokens, finished 2026-12-04T15:01:02+00:00)

## Summary

The frozen corpus of 17 documents was grouped into 6 topics: (1) Checkpointing long-running agents — 4 docs covering snapshot schema versions, incremental deltas, retention policies, atomic writes, coordinated vs uncoordinated checkpoints, SQLite/networked backends, durable queues, idempotent side effects, and recovery; (2) Distributed consensus and quorum replication — 2 docs on quorum reads/writes (R + W > N), two-phase commit, vector clocks, idempotency keys, linearizable reads, network partitions, leader election; (3) GPU cluster energy efficiency — 1 doc on NVML/PUE measurement, energy breakdown by workload, carbon-aware scheduling, power capping, model packing; (4) NLP models: tokenization and transformers — 2 docs on subword tokenization, scaled dot-product attention, multi-head attention, RoPE, O(n^2) complexity; (5) Search and information retrieval — 5 docs on inverted indexes, BM25, HNSW, hybrid retrieval with reciprocal rank fusion, positional postings, search-after cursors, precision at k; (6) LSM-tree / KV storage engines — 3 docs on memtable flushes, compaction, tombstones, bloom filters, read/write amplification, level size multiplier. Each topic was confirmed with at least one exact L2 quote from source text. All 17 documents are assigned; none are unassigned.

## Topics

### 1. Checkpointing long-running agents

`checkpointing` - Documents about capturing agent state to restart computations without repeating completed work, covering snapshot schema versions, incremental deltas, retention policies, atomic writes, coordinated vs uncoordinated checkpoints, SQLite/networked storage backends, durable queues, idempotent side effects, and recovery procedures.

Documents (4):
- `doc-09724d9b05` [Checkpoint troubleshooting guide](../checkpointing/checkpoint_troubleshooting.md) - `data/checkpointing/checkpoint_troubleshooting.md`
- `doc-374f344911` [Lecture: checkpointing long-running agents](../checkpointing/agent_checkpointing_lecture.md) - `data/checkpointing/agent_checkpointing_lecture.md`
- `doc-f793542439` [Tern snapshot library](../checkpointing/tern_snapshot_library.md) - `data/checkpointing/tern_snapshot_library.md`
- `doc-fa60f02bad` [Postmortem: checkpoint restore failure (November 2026)](../checkpointing/checkpoint_postmortem_2026-11.md) - `data/checkpointing/checkpoint_postmortem_2026-11.md`

Evidence (L2):
> A checkpoint captures enough state to restart a computation without repeating completed work.  
> - `doc-374f344911` `doc-374f344911#f002` lines 13-13 (data/checkpointing/agent_checkpointing_lecture.md)

### 2. Distributed consensus and quorum replication

`distributed-consensus` - Notes on quorum replication in distributed systems, covering two-phase commit, hinted handoff, heartbeats, log compaction, membership changes, vector clocks, idempotency keys, linearizable reads, quorum reads and writes (R + W > N), replicated logs, network partitions, and leader election.

Documents (2):
- `doc-5e531cfb51` [Lecture: Raft consensus](../distributed/raft_consensus_lecture.md) - `data/distributed/raft_consensus_lecture.md`
- `doc-a0b417026f` [Quorum replication notes](../distributed/quorum_replication_notes.md) - `data/distributed/quorum_replication_notes.md`

Evidence (L2):
> A replicated log is agreed on by a majority of nodes before an entry is considered committed.  
> - `doc-a0b417026f` `doc-a0b417026f#f003` lines 14-14 (data/distributed/quorum_replication_notes.md)

### 3. GPU cluster energy efficiency

`gpu-energy` - Course notes on how large GPU clusters consume energy during training and inference, measurement methods (NVML sampling, node-level meters, PUE), where energy goes (large-batch training vs small-batch inference vs memory-bound decoding), and scheduling techniques (carbon-aware scheduling, power capping, model packing).

Documents (1):
- `doc-32642b59af` [GPU cluster energy efficiency: measurement and scheduling](../ml/gpu_cluster_energy_efficiency.md) - `data/ml/gpu_cluster_energy_efficiency.md`

Evidence (L2):
> Power is sampled from the accelerator's on-board sensor (NVML) every 100 ms and integrated to joules.  
> - `doc-32642b59af` `doc-32642b59af#f002` lines 7-7 (data/ml/gpu_cluster_energy_efficiency.md)

### 4. NLP models: tokenization and transformers

`nlp-transformers` - Notes on tokenization in language models and RAG, subword tokenization, self-attention, transformer blocks, context windows, embeddings, learning-rate warmup, beam search, fine-tuning, RAG, prompt templates, and held-out evaluation; plus scaled dot-product attention, multi-head attention, positional embeddings/RoPE, and O(n^2) complexity.

Documents (2):
- `doc-476440a9fb` [Course notes: Transformers and self-attention](../ml/transformers_attention.md) - `data/ml/transformers_attention.md`
- `doc-7007096229` [Lecture 9: tokenization](../ml/lecture09_tokenization.md) - `data/ml/lecture09_tokenization.md`

Evidence (L2):
> Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k)) V  
> - `doc-476440a9fb` `doc-476440a9fb#f002` lines 6-6 (data/ml/transformers_attention.md)

### 5. Search and information retrieval

`search-ir` - Documents on inverted indexes, BM25 scoring, analyzers, HNSW approximate nearest neighbour graphs, hybrid retrieval with reciprocal rank fusion, phrase queries with positional postings, keyword fields, search-after cursors, dense retrieval with cosine similarity, navigational indexes, query expansion, highlighting, and evaluation with precision at k.

Documents (5):
- `doc-2946594d8e` [Elasticsearch mapping cheat sheet](../search/es_mapping_cheatsheet.md) - `data/search/es_mapping_cheatsheet.md`
- `doc-598242cc5e` [NLP & IR Course - Lecture 3: The Inverted Index](../search/lecture03_inverted_index.md) - `data/search/lecture03_inverted_index.md`
- `doc-5c280cfcbe` [NLP & IR Course - Lecture 7: Query processing](../search/lecture07_query_processing.md) - `data/search/lecture07_query_processing.md`
- `doc-9c8604b4b6` [Lecture 5: BM25 deep dive](../search/lecture05_bm25_deep_dive.md) - `data/search/lecture05_bm25_deep_dive.md`
- `doc-d778716962` [RFC-0042: hybrid search for the course portal](../search/hybrid_search_design_rfc.md) - `data/search/hybrid_search_design_rfc.md`

Evidence (L2):
> Tokenize each document into terms (split on whitespace and punctuation).  
> - `doc-598242cc5e` `doc-598242cc5e#f003` lines 9-9 (data/search/lecture03_inverted_index.md)

### 6. LSM-tree / KV storage engines

`lsm-storage` - Notes on log-structured storage engines: memtable flushes to immutable sorted files, range scans merging iterators across levels, page caches, checksums, compaction merging overlapping files and dropping tombstones, configuration knobs (memtable size, level size multiplier, fsync cadence), monitoring counters, failure handling, and known limitations.

Documents (3):
- `doc-1943f6eed8` [LSM Tuning Guide](../storage/lsm_tuning_guide.txt) - `data/storage/lsm_tuning_guide.txt`
- `doc-283b77b79a` [Marlin Log Store design](../storage/marlin_log_store.md) - `data/storage/marlin_log_store.md`
- `doc-818e689eef` [Kestrel KV: architecture notes](../storage/kestrel_kv_architecture.md) - `data/storage/kestrel_kv_architecture.md`

Evidence (L2):
> The engine keeps recent writes in an in-memory table and flushes it to an immutable sorted file when it reaches 64 MB.  
> - `doc-1943f6eed8` `doc-1943f6eed8#f003` lines 14-14 (data/storage/lsm_tuning_guide.txt)

## Not covered

Every document in the snapshot was read (L1) and assigned to a topic.

## Coverage

| document_id | path | L1 read | topics |
|---|---|---|---|
| `doc-374f344911` | data/checkpointing/agent_checkpointing_lecture.md | yes | checkpointing |
| `doc-fa60f02bad` | data/checkpointing/checkpoint_postmortem_2026-11.md | yes | checkpointing |
| `doc-09724d9b05` | data/checkpointing/checkpoint_troubleshooting.md | yes | checkpointing |
| `doc-f793542439` | data/checkpointing/tern_snapshot_library.md | yes | checkpointing |
| `doc-a0b417026f` | data/distributed/quorum_replication_notes.md | yes | distributed-consensus |
| `doc-5e531cfb51` | data/distributed/raft_consensus_lecture.md | yes | distributed-consensus |
| `doc-32642b59af` | data/ml/gpu_cluster_energy_efficiency.md | yes | gpu-energy |
| `doc-7007096229` | data/ml/lecture09_tokenization.md | yes | nlp-transformers |
| `doc-476440a9fb` | data/ml/transformers_attention.md | yes | nlp-transformers |
| `doc-2946594d8e` | data/search/es_mapping_cheatsheet.md | yes | search-ir |
| `doc-d778716962` | data/search/hybrid_search_design_rfc.md | yes | search-ir |
| `doc-598242cc5e` | data/search/lecture03_inverted_index.md | yes | search-ir |
| `doc-9c8604b4b6` | data/search/lecture05_bm25_deep_dive.md | yes | search-ir |
| `doc-5c280cfcbe` | data/search/lecture07_query_processing.md | yes | search-ir |
| `doc-818e689eef` | data/storage/kestrel_kv_architecture.md | yes | lsm-storage |
| `doc-1943f6eed8` | data/storage/lsm_tuning_guide.txt | yes | lsm-storage |
| `doc-283b77b79a` | data/storage/marlin_log_store.md | yes | lsm-storage |
