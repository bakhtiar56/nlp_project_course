# Overview — scenario-b-langsearch

**Goal:** Research state-storage approaches for LLM agents. Find sources yourself, study them, compare limitations and write an evidence-backed overview. Stay within budget and state what remains unverified.

## Introduction: State Storage for LLM Agents

# State Storage for LLM Agents: Approaches, Limitations, and Comparison

LLMs are stateless by design at the model level — every inference call receives a context window and produces output with zero carry-forward [E003]. A stateless AI feature extends this property to the entire stack: input goes in, output comes out, nothing is persisted [E004]. Persistent LLM agents, by contrast, maintain a continuous sense of self and history, unlike stateless chatbots that start fresh with every interaction [E001]. This overview surveys state-storage approaches for LLM agents, compares their limitations side by side, and states what remains unverified.

**Sources (5 fetched pages):**
1. leapnonprofit.org — "Building Persistent LLM Agents: A Practical Guide to Memory and State Management"
2. tianpan.co — "Stateful vs Stateless AI Features: The Architectural Difference"
3. dreaming.press — "LangGraph Checkpointer: Postgres vs Redis Backend"
4. fast.io — "Best Database Solutions for AI Agents 2026 & Beyond"
5. dev.to — "Beyond Chatbot Wrappers: Designing Velocity Architecture for Production Multi-Agent Systems"

## State-Storage Approaches

## 1. Short-Term / Working Memory (Context Window / RAM)
The model's context window itself acts as short-term memory for a single request. Redis provides sub-millisecond retrieval speeds for short-term memory cache [E002]. Session memory (Redis/in-memory KV) offers sub-ms reads with hours TTL [tianpan.co lines 75-101].

## 2. Semantic / Archival Memory (Vector Databases)
Vector stores are essential for semantic retrieval (RAG) but are poor at handling structured relationships, transactional integrity, or large binary files [E008]. Semantic/archival memory (vector DB + KV store) offers 200–500ms retrieval with indefinite lifespan [tianpan.co lines 75-101].

## 3. Structured State (Relational / NoSQL Databases)
PostgresSaver.setup() creates TABLES — a permanent, queryable ledger [E007]. PostgreSQL is the default for AI apps with pgvector double duty; Supabase adds real-time subscriptions; best for user management, billing, multi-tenant, mission-critical state [fast.io lines 75-112]. Episodic memory (PostgreSQL/MongoDB) offers 1–10ms reads with days-to-months lifespan [tianpan.co lines 75-101].

## 4. LangGraph Checkpointers
A LangGraph checkpointer is the agent's program counter plus stack, persisted — it writes an immutable StateSnapshot keyed by thread_id after every super-step [E006]. PostgresSaver is the first-party production default in the langchain-ai monorepo, with a LangGraph Platform managed option; RedisSaver uses RediSearch indices with TTL-based expiry (default_ttl, refresh_on_read) as a cache for high-churn short-lived conversations [dreaming.press lines 75-94].

## 5. Multi-Layer Architecture
A complete agent architecture typically consists of four storage layers: short-term memory (context window/RAM), semantic memory (vector databases), structured state (relational or NoSQL databases) [E009]. Most production AI agents combine multiple storage types — e.g., Postgres for jobs/user state, Fastio for input/output artifacts, Pinecone for documentation context — so the vector DB doesn't clog with metadata and SQL doesn't bloat with file blobs [E012].

## Limitations Comparison: Side by Side

| Approach | Key Limitations | Source |
|---|---|---|
| **Vector stores** | Poor at structured relationships, transactional integrity, or large binary files | [E008] |
| **Redis / short-term cache** | TTL-based expiry means data can disappear; cache for high-churn short-lived conversations only, not durable state | [E007], dreaming.press lines 75-94 |
| **Postgres / relational** | Permanent ledger rows — heavier than Redis; not optimized for semantic search without pgvector | [E007], fast.io lines 75-112 |
| **Monolithic prompts / context window** | Brittle; context windows get polluted; debugging an opaque API call is a nightmare; context degradation / "lost in the middle"; zero fault tolerance; high latency | [E010], dev.to lines 75-117 |
| **Stateful systems generally** | Cost 2–3x the operational cost of equivalent stateless systems; ~90% of production agent failures trace back to context window issues; state you can't inspect is state you can't debug | [E011], tianpan.co lines 151-155 |
| **Stale memory** | A stale memory that was never invalidated can become an invisible bug in stateful AI systems | [E005], tianpan.co lines 24-24 |

**Cross-cutting limitations:** Stale/invalidated memory is an invisible bug [E005]; uninspectable state is undebuggable state [E011]; stateful systems carry 2–3x operational overhead [E011]; context window pollution and "lost in the middle" degrade monolithic prompt approaches [E010].

## What Remains Unverified

1. **Two candidate sources returned 404** and were not replaced: dasroot.net (cognee vs mem0 comparison) and a dev.to "AI Agent Memory State Management Guide 2026." Their content could not be verified.
2. **The 2–3x operational cost figure and the ~90% production-failure attribution to context window issues** come from a single source (tianpan.co) and were not independently corroborated.
3. **MemBench (mid-2025) evaluation results** for memory performance across factual accuracy and reflective capability were mentioned but not independently verified [leapnonprofit.org lines 75-99].
4. **LangGraph Platform managed option** for PostgresSaver was mentioned but not independently verified beyond the dreaming.press page.
5. **No primary research papers or vendor documentation** were consulted; all evidence comes from blog posts and guides, which may contain promotional bias.
