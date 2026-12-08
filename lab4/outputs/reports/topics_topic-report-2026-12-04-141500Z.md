# Corpus topic report - topic-report-2026-12-04T14:15:00Z

- **Status:** COMPLETE
- **Run id:** `topic-report-2026-12-04T14:15:00Z` (Temporal workflow `topic-report-2026-12-04T14:15:00Z`, scheduled for 2026-12-04T14:15:00+00:00)
- **Corpus snapshot:** 16 documents frozen from L0 at 2026-12-04T14:15:00+00:00 (folder `_reports` excluded); L1 read for 16/16
- **Analysis task:** harness task `topics-topic-report-2026-12-04T141500Z` (1 process run(s), 9 model calls, 116,152 tokens, finished 2026-12-04T14:15:49+00:00)

## Summary

The corpus of 16 documents organizes into 5 topics: (1) Checkpointing and recovery for long-running agents (4 docs) covering snapshot schema versions, incremental deltas, retention policies, atomic writes, coordinated vs uncoordinated checkpoints, SQLite/networked storage backends, and recovery procedures; (2) Distributed systems: quorum replication and consensus (2 docs) covering R+W>N quorum, two-phase commit, vector clocks, idempotency keys, linearizable reads, leader election, and network partitions; (3) Machine learning: tokenization and transformers (2 docs) covering subword tokenization, self-attention, transformer blocks, context windows, embeddings, and RAG; (4) Search and information retrieval (5 docs) covering inverted indexes, BM25 scoring, HNSW, hybrid retrieval with reciprocal rank fusion, positional postings, and evaluation with precision at k; (5) Storage engines: LSM trees and key-value stores (3 docs) covering copy-on-write trees, memtables, write-ahead logs, bloom filters, size-tiered compaction, tombstones, and write/read amplification. Every document is assigned to a topic; none are unassigned.

## Topics

### 1. Checkpointing and recovery for long-running agents

`checkpointing` - Documents covering how checkpoints capture agent state to restart computations without repeating completed work, including snapshot schema versions, incremental deltas, retention policies, atomic writes, coordinated vs uncoordinated checkpoints, SQLite and networked storage backends, and recovery procedures that replay message history and reattach pending tool calls.

Documents (4):
- `doc-09724d9b05` [Checkpoint troubleshooting guide](data/checkpointing/checkpoint_troubleshooting.md)
- `doc-374f344911` [Lecture: checkpointing long-running agents](data/checkpointing/agent_checkpointing_lecture.md)
- `doc-f793542439` [Tern snapshot library](data/checkpointing/tern_snapshot_library.md)
- `doc-fa60f02bad` [Postmortem: checkpoint restore failure (November 2026)](data/checkpointing/checkpoint_postmortem_2026-11.md)

Evidence (L2):
> A checkpoint captures enough state to restart a computation without repeating completed work.  
> - `doc-374f344911` `doc-374f344911#f001` lines 7-7 (data/checkpointing/agent_checkpointing_lecture.md)
> Incremental checkpoints store only the delta since the previous snapshot, which keeps them small.  
> - `doc-374f344911` `doc-374f344911#f001` lines 6-6 (data/checkpointing/agent_checkpointing_lecture.md)
> Coordinated checkpoints pause all workers at a barrier, while uncoordinated ones risk inconsistent cuts.  
> - `doc-374f344911` `doc-374f344911#f001` lines 9-9 (data/checkpointing/agent_checkpointing_lecture.md)

### 2. Distributed systems: quorum replication and consensus

`distributed-systems` - Documents covering quorum replication in distributed systems, including two-phase commit, hinted handoff, heartbeats, log compaction, membership changes, vector clocks, idempotency keys, linearizable reads, quorum reads and writes (R + W > N), replicated logs, network partitions, and leader election behavior.

Documents (2):
- `doc-5e531cfb51` [Lecture: Raft consensus](data/distributed/raft_consensus_lecture.md)
- `doc-a0b417026f` [Quorum replication notes](data/distributed/quorum_replication_notes.md)

Evidence (L2):
> Quorum reads and writes guarantee overlap when R + W is greater than N.  
> - `doc-a0b417026f` `doc-a0b417026f#f002` lines 10-10 (data/distributed/quorum_replication_notes.md)
> Two-phase commit blocks if the coordinator fails after the prepare phase.  
> - `doc-a0b417026f` `doc-a0b417026f#f002` lines 6-6 (data/distributed/quorum_replication_notes.md)
> Vector clocks detect concurrent updates that need to be reconciled.  
> - `doc-a0b417026f` `doc-a0b417026f#f002` lines 9-9 (data/distributed/quorum_replication_notes.md)

### 3. Machine learning: tokenization and transformers

`ml-transformers` - Documents covering tokenization in the context of language models and retrieval-augmented generation, including subword tokenization for rare words, self-attention, transformer blocks, context windows, embeddings, learning-rate warmup, beam search, fine-tuning, RAG, prompt templates, and held-out evaluation.

Documents (2):
- `doc-476440a9fb` [Course notes: Transformers and self-attention](data/ml/transformers_attention.md)
- `doc-7007096229` [Lecture 9: tokenization](data/ml/lecture09_tokenization.md)

Evidence (L2):
> Tokenizers split text into subword units so that rare words are still representable.  
> - `doc-7007096229` `doc-7007096229#f002` lines 6-6 (data/ml/lecture09_tokenization.md)
> Self-attention lets every token attend to every other token in the sequence.  
> - `doc-7007096229` `doc-7007096229#f002` lines 8-8 (data/ml/lecture09_tokenization.md)
> The transformer block combines multi-head attention, a feed-forward layer and residual connections.  
> - `doc-7007096229` `doc-7007096229#f002` lines 10-10 (data/ml/lecture09_tokenization.md)

### 4. Search and information retrieval

`search-ir` - Documents covering search engine internals including inverted indexes, BM25 scoring, analyzers, HNSW approximate nearest neighbour graphs, hybrid retrieval with reciprocal rank fusion, phrase queries with positional postings, keyword fields, pagination with search-after cursors, dense retrieval with cosine similarity, navigational indexes, query expansion, highlighting, and evaluation with judged queries and precision at k.

Documents (5):
- `doc-2946594d8e` [Elasticsearch mapping cheat sheet](data/search/es_mapping_cheatsheet.md)
- `doc-598242cc5e` [NLP & IR Course - Lecture 3: The Inverted Index](data/search/lecture03_inverted_index.md)
- `doc-5c280cfcbe` [NLP & IR Course - Lecture 7: Query processing](data/search/lecture07_query_processing.md)
- `doc-9c8604b4b6` [Lecture 5: BM25 deep dive](data/search/lecture05_bm25_deep_dive.md)
- `doc-d778716962` [RFC-0042: hybrid search for the course portal](data/search/hybrid_search_design_rfc.md)

Evidence (L2):
> An inverted index maps each term to the documents that contain it.  
> - `doc-2946594d8e` `doc-2946594d8e#f001` lines 6-6 (data/search/es_mapping_cheatsheet.md)
> BM25 scores a document by term frequency, inverse document frequency and a length normalization factor.  
> - `doc-2946594d8e` `doc-2946594d8e#f001` lines 7-7 (data/search/es_mapping_cheatsheet.md)
> Approximate nearest neighbour graphs such as HNSW trade a little recall for much lower latency.  
> - `doc-2946594d8e` `doc-2946594d8e#f001` lines 9-9 (data/search/es_mapping_cheatsheet.md)

### 5. Storage engines: LSM trees and key-value stores

`storage-lsm` - Documents covering log-structured storage engines including Kestrel KV's copy-on-write trees, page caches, write-ahead log, memory table, immutable sorted files with sparse indexes and bloom filters, tombstones, size-tiered compaction with level size multiplier, write amplification, read amplification, manifest file, checksums, bulk loading, and known limitations around compaction space and range scans.

Documents (3):
- `doc-1943f6eed8` [LSM Tuning Guide](data/storage/lsm_tuning_guide.txt)
- `doc-283b77b79a` [Marlin Log Store design](data/storage/marlin_log_store.md)
- `doc-818e689eef` [Kestrel KV: architecture notes](data/storage/kestrel_kv_architecture.md)

Evidence (L2):
> Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation.  
> - `doc-818e689eef` `doc-818e689eef#f001` lines 6-6 (data/storage/kestrel_kv_architecture.md)
> Each sorted file carries a sparse index and a bloom filter so that point lookups rarely touch more than one file.  
> - `doc-818e689eef` `doc-818e689eef#f001` lines 8-8 (data/storage/kestrel_kv_architecture.md)
> The write path appends every mutation to the log before it is applied to the memory table.  
> - `doc-818e689eef` `doc-818e689eef#f001` lines 8-8 (data/storage/kestrel_kv_architecture.md)

## Not covered

Every document in the snapshot was read (L1) and assigned to a topic.

## Coverage

| document_id | path | L1 read | topics |
|---|---|---|---|
| `doc-374f344911` | data/checkpointing/agent_checkpointing_lecture.md | yes | checkpointing |
| `doc-fa60f02bad` | data/checkpointing/checkpoint_postmortem_2026-11.md | yes | checkpointing |
| `doc-09724d9b05` | data/checkpointing/checkpoint_troubleshooting.md | yes | checkpointing |
| `doc-f793542439` | data/checkpointing/tern_snapshot_library.md | yes | checkpointing |
| `doc-a0b417026f` | data/distributed/quorum_replication_notes.md | yes | distributed-systems |
| `doc-5e531cfb51` | data/distributed/raft_consensus_lecture.md | yes | distributed-systems |
| `doc-7007096229` | data/ml/lecture09_tokenization.md | yes | ml-transformers |
| `doc-476440a9fb` | data/ml/transformers_attention.md | yes | ml-transformers |
| `doc-2946594d8e` | data/search/es_mapping_cheatsheet.md | yes | search-ir |
| `doc-d778716962` | data/search/hybrid_search_design_rfc.md | yes | search-ir |
| `doc-598242cc5e` | data/search/lecture03_inverted_index.md | yes | search-ir |
| `doc-9c8604b4b6` | data/search/lecture05_bm25_deep_dive.md | yes | search-ir |
| `doc-5c280cfcbe` | data/search/lecture07_query_processing.md | yes | search-ir |
| `doc-818e689eef` | data/storage/kestrel_kv_architecture.md | yes | storage-lsm |
| `doc-1943f6eed8` | data/storage/lsm_tuning_guide.txt | yes | storage-lsm |
| `doc-283b77b79a` | data/storage/marlin_log_store.md | yes | storage-lsm |
