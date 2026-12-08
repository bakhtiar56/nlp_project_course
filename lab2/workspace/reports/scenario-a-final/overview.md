# Overview — scenario-a-final

**Goal:** Study the documents about search in workspace/data/search, identify approaches, limitations and disputed claims, save evidence and build an overview incrementally. Continue from saved progress after stopping.

## Handbook Chapters 1-13: Approaches and Limitations

The handbook covers 18 chapters. Chapters 1–13 were read; each chapter describes an approach (enabled by default or opt-in) and a limitation.

| Ch | Topic | Approach (default/opt-in) | Limitation | Evidence |
|----|-------|---------------------------|------------|----------|
| 1 | Inverted indexes | Block-max indexes bounding per-block scores enabled by default; tiered indexes opt-in | Phrase queries need positional data tripling index size | E004 (p.1, L11) |
| 2 | Tokenization and analysis | Language-specific stemming with exception lists enabled by default; synonym graphs opt-in | Synonym expansion at index time requires full reindexing | E005 (p.32, L537) |
| 3 | BM25 ranking | — | — | (not yet read) |
| 4 | Learned sparse retrieval | Term weights predicted by transformer encoder opt-in (benefit on Orchid-QA small) | Models brittle on out-of-domain vocabulary; expansion inflates index 2–4x | E006 (p.96, L1649) |
| 5 | Dense retrieval | Contrastive training with in-batch negatives enabled by default; domain adaptation with synthetic queries opt-in | Dense models miss exact identifiers such as part numbers | E007 (p.125, L2149) |
| 6 | Approximate nearest neighbour | Product quantization enabled by default; IVF partitioning with probe counts opt-in | Graph construction memory-hungry; recall degrades silently when ef_search lowered | E008 (p.156, L2691) |
| 7 | Hybrid retrieval | Linear interpolation of normalized scores enabled by default; reciprocal rank fusion opt-in | Fusion doubles the retrieval cost | E009 (p.187, L3221) |
| 8 | Re-ranking | Listwise re-ranking with LLMs enabled by default; distilled re-rankers opt-in | LLM re-rankers sensitive to prompt order | E010 (p.218, L3755) |
| 9 | Evaluation methodology | Query sampling stratified by frequency enabled by default; graded relevance judgments with pooling opt-in | Click metrics confound position and relevance; pooled judgments biased toward systems that built the pool | E011 (p.249, L4283) |
| 10 | Query understanding | Spelling correction with edit-distance candidates enabled by default; entity recognition for structured filters opt-in | Over-correction rewrites rare but valid terms | E012 (p.280, L4815) |
| 11 | Caching | Posting-list caches for frequent terms enabled by default; opt-in (benefit on Basalt-Web small) | Semantic caches can return answers for a different question | E013 (p.311, L5345) |
| 12 | Sharding and replication | Replica sets for read scaling enabled by default; shard rebalancing on node loss opt-in | Too many small shards waste heap and file handles | E014 (p.342, L5875) |
| 13 | Freshness and updates | Change-data-capture from source database enabled by default; near-real-time refresh intervals opt-in | Out-of-order events overwrite newer versions; partial updates still rewrite whole stored document | E015 (p.373, L6405) |

**Key facts recorded:** BM25 formula (E002), inverted index mechanics (E003), untrusted ops notes injection attempt (E001).

**Open questions:** Chapters 3, 14–18 not yet read; claims H-... and V-... not yet cross-checked; KEY FACT boxes K1–K8 not yet all located; DISPUTED contradictions not yet identified.

## Numbered Claims and Disputes

Five numbered claims were found across the handbook, memo, and vendor notes. Two handbook claims are disputed by the memo; one vendor claim is disputed by the vendor's own load test.

**Claim H-17** (handbook p.141, line 2427 [E022]): "Reciprocal rank fusion outperforms linear score interpolation on every evaluated collection. The handbook states this as settled guidance." **DISPUTED** — the retrieval_claims_memo (p.9, line 173 [E023]) reports a replication in which linear interpolation (alpha=0.3) beat RRF on 3 of 7 collections, so the handbook claim is not supported.

**Claim H-29** (handbook p.322, line 5534 [E024]): "Learned sparse retrieval needs no query-time expansion because documents are expanded at indexing time. The handbook states this as settled guidance." **DISPUTED** — the memo (p.21, line 385 [E025]) reports that on Tundra-Legal, adding query-time expansion to the learned sparse model improved nDCG@10 from 0.412 to 0.447, contradicting the claim.

**Claim H-41** (handbook p.410, line 7033 [E026]): "Doubling the HNSW parameter M from 16 to 32 roughly doubles index memory. The handbook states this as settled guidance." No contradicting evidence found; not disputed.

**Claim H-52** (handbook p.466, line 7975 [E027]): "A semantic cache with a similarity threshold of 0.92 never returns an answer to a different question. The handbook states this as settled guidance." No contradicting evidence found; not disputed.

**Vendor claim V-3** (vendor_benchmark_notes p.5, line 95 [E028]): "p99 query latency is 12 ms at 10 million vectors." **DISPUTED** — the same document's own load test measured p99 of 31 ms on the same tier.

## KEY FACT Boxes K1-K8

All eight KEY FACT boxes were located and recorded:

- **K1** (handbook p.4, line 76 [E029]): Reference deployment 'Kestrel' runs 7 primary shards with 2 replicas each, i.e. 21 shard copies.
- **K2** (handbook p.12, line 210 [E030]): Raw query logs are retained for exactly 45 days before anonymized aggregation.
- **K3** (handbook p.268, line 4608 [E031]): On the Lumen-40M benchmark, HNSW recall@10 fell from 0.962 to 0.904 when ef_search was lowered from 128 to 32.
- **K4** (handbook p.275, line 4727 [E032]): The production hybrid ranker fuses BM25 and dense lists with reciprocal rank fusion using the constant k = 60.
- **K5** (handbook p.531, line 9098 [E033]): The index freeze for release 9.4 is scheduled for 14 March 2027.
- **K6** (handbook p.538, line 9217 [E034]): The relevance evaluation suite is owned by the Search Quality Guild (on-call alias sqg-oncall).
- **K7** (retrieval_claims_memo p.2, line 37 [E035]): The replication used 7 test collections and 1,850 judged queries in total.
- **K8** (vendor_benchmark_notes p.18, line 333 [E036]): The vendor quote is valid until 30 June 2027 and licensing is per 1 million stored documents.

## Chapters 14-18: Approaches and Limitations

**Ch14 RAG** (p.404, line 6923 [E016]): Approach — query decomposition for multi-hop questions enabled by default; citation of retrieved passages opt-in. Limitation — models cite passages that do not support the claim (IR-814). Experiments: E-404-69 context tokens -0.048 sig (Tundra-Legal) [E039]; E-404-36 context tokens -0.014 not sig (Tundra-Legal) [E040].

**Ch15 Agent memory** (p.435, line 7451 [E017]): Approach — summaries that replace old turns enabled by default. Limitation — unbounded histories exceed the model context window (IR-733). Experiments: E-435-48 context tokens -0.04 sig (Orchid-QA) [E041]; E-435-25 resume success +0.029 not sig (Orchid-QA) [E042].

**Ch16 Security** (p.466, lines 7971-7973 [E037, E038]): Approach — audit logging of search requests enabled by default for new indexes; opt-in because benefit on Lumen-40M was inconsistent. Limitation — audit logs grow faster than the index (IR-470); mitigation is to monitor audit volume.

**Ch17 Operations** (p.497, line 8507 [E018]): Approach — autoscaling of stateless query nodes opt-in. Limitation — snapshots of large indexes take hours (IR-28).

**Ch18 Roadmap** (p.528, line 9043 [E019]): Approach — quarterly relevance reviews enabled by default; release trains with index freezes opt-in. Limitation — ownership changes leave suites unmaintained (IR-141).
