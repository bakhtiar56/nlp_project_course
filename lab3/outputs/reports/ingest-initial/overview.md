# Overview — ingest-initial

**Goal:** Organize and ingest every file in 'input' into the L0/L1/L2 corpus and Elasticsearch. Use topic folders by technical subject: storage (storage engines, logs, file formats), checkpointing (checkpoints, snapshots, recovery), search (information retrieval, indexing, Elasticsearch), distributed (consensus, replication, RPC), ml (models, NLP, agents); keep projects, meetings and instructions folders for project documents, meeting notes and how-to guides.

## Ingestion report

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
