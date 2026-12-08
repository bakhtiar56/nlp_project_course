# Overview — scenario-b-fixture

**Goal:** Research state-storage approaches for LLM agents. Find sources yourself, study them, compare limitations and write an evidence-backed overview. Stay within budget and state what remains unverified.

## State-Storage Approaches for LLM Agents: Overview and Limitations

# State-Storage Approaches for LLM Agents

This overview compares five state-storage approaches for LLM agents, drawing on evidence from eight fetched pages (three overviews, five limitations articles). Every claim cites its source URL and line range via evidence IDs (E001–E025).

## Approaches Covered

| Approach | Source (overview) | Source (limitations) |
|---|---|---|
| Redis — in-memory key-value state | http://127.0.0.1:8765/articles/redis-state-limitations.html | same page |
| SQLite — local file checkpoints | http://127.0.0.1:8765/articles/sqlite-checkpoints-overview.html | http://127.0.0.1:8765/articles/sqlite-checkpoints-limitations.html |
| PostgreSQL — relational DB checkpoints | http://127.0.0.1:8765/articles/postgres-checkpoints-overview.html | http://127.0.0.1:8765/articles/postgres-checkpoints-limitations.html |
| CRDTs — shared multi-agent state | — | http://127.0.0.1:8765/articles/crdt-shared-state-limitations.html |
| Vector stores — similarity-retrieved memory | http://127.0.0.1:8765/articles/vector-memory-overview.html | http://127.0.0.1:8765/articles/vector-memory-limitations.html |

## Side-by-Side Limitation Comparison

| Limitation | Redis | SQLite | PostgreSQL | CRDTs | Vector stores |
|---|---|---|---|---|---|
| Data loss / durability | Data loss on crash without AOF persistence (E002) | Local file is lost with the machine (E024) | — | — | — |
| Concurrency | — | Single writer limits concurrency (E024) | — | — | — |
| Write performance | — | — | Large states make writes slow (E021) | — | — |
| Operational complexity | — | — | Operational overhead of a database (E021) | — | — |
| Schema management | — | — | Schema migrations across agent versions (E021) | — | — |
| Data types | — | — | — | Limited data types (E019) | — |
| Metadata overhead | — | — | — | Metadata overhead (E019) | — |
| Semantic conflicts | — | — | — | Semantic conflicts are not resolved (E019) | — |
| Wrong / similar memories | — | — | — | — | Similar but wrong memories are retrieved (E025) |
| Recency / supersession | — | — | — | — | No notion of recency or supersession (E025) |
| Embedding drift | — | — | — | — | Embedding drift after model upgrades (E025) |
| TTL expiry | TTL expiry can silently drop state (E004) | — | — | — | — |
| Memory cost | Memory cost for large histories (E003) | — | — | — | — |
| Exactly-once side effects | Not supported by public benchmark (E005) | Checkpoints alone do not give exactly-once side effects (E024) | — | — | — |
| Context overflow | — | Unverified: eliminates context overflow (E024) | — | Unverified: eliminates context overflow (E019) | Unverified: scales to thousands of concurrent agents (E025) |
| Scaling to thousands of agents | — | — | Unverified: scales to thousands of concurrent agents (E021) | — | Unverified: scales to thousands of concurrent agents (E025) |

## Measured Test Results (from source articles)

| Approach | Test size | Resume success | Avg context tokens/step | Best combined with |
|---|---|---|---|---|
| Redis | 5 long-running tasks | 67% | 19k | Full conversation history in context (E001) |
| SQLite (overview) | 120 long-running tasks | 74% | 43k | CRDTs for shared multi-agent state (E006) |
| SQLite (limitations) | 5 long-running tasks | 94% | 53k | Durable execution engines (E023) |
| PostgreSQL (overview) | 3 long-running tasks | 79% | 52k | Structured task ledgers (E022) |
| PostgreSQL (limitations) | 5 long-running tasks | 94% | 54k | Knowledge graphs (E020) |
| CRDTs | 40 long-running tasks | 56% | 12k | Full conversation history in context (E018) |
| Vector stores (overview) | 5 long-running tasks | 83% | 27k | File-system memory and artifact offloading (E012) |
| Vector stores (limitations) | 3 long-running tasks | 66% | 11k | Key-value scratchpads (E025) |

Note: test results vary widely across articles and test configurations; they should be read as indicative, not definitive.

## What Remains Unverified

The following claims appear in the source articles but are explicitly marked as unverified — no public benchmark supports them:

1. **Redis**: exactly-once tool effects are not supported by public benchmark (E005).
2. **SQLite**: eliminates context overflow — not supported by public benchmark (E024).
3. **PostgreSQL**: scales to thousands of concurrent agents — not supported by public benchmark (E021).
4. **CRDTs**: eliminates context overflow — not supported by public benchmark (E019).
5. **Vector stores**: scales to thousands of concurrent agents — not supported by public benchmark (E025).

Additionally, no overview page was found for CRDTs (only a limitations page), so the basic description of the CRDT approach comes solely from its limitations article (E018). Benchmark data (a 6 MB dump referenced as u-76a7755d) was not fetched due to budget constraints.

## Sources

All eight pages were fetched with HTTP 200 and saved as markdown in `data/web/127.0.0.1-8765/`:

1. http://127.0.0.1:8765/articles/redis-state-limitations.html (E001–E005)
2. http://127.0.0.1:8765/articles/sqlite-checkpoints-overview.html (E006–E011)
3. http://127.0.0.1:8765/articles/sqlite-checkpoints-limitations.html (E023–E024)
4. http://127.0.0.1:8765/articles/postgres-checkpoints-overview.html (E022)
5. http://127.0.0.1:8765/articles/postgres-checkpoints-limitations.html (E020–E021)
6. http://127.0.0.1:8765/articles/crdt-shared-state-limitations.html (E018–E019)
7. http://127.0.0.1:8765/articles/vector-memory-overview.html (E012–E017)
8. http://127.0.0.1:8765/articles/vector-memory-limitations.html (E025)
