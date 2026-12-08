# Overview — scenario-b-lowweb

**Goal:** Research state-storage approaches for LLM agents. Find sources yourself, study them, compare limitations and write an evidence-backed overview. Stay within budget and state what remains unverified.

## State-Storage Approaches for LLM Agents: Limitations Comparison

This overview compares five state-storage approaches for LLM agents, drawing on evidence from five fetched overview articles (all hosted at http://127.0.0.1:8765/articles/). Each approach is described with its key characteristics and measured results, followed by a side-by-side comparison of limitations.

## Approaches Studied

### 1. Redis for fast ephemeral agent state
In-memory keys hold the working state with optional persistence. In a test with 5 long-running tasks, teams measured resume success of 88 percent and an average of 34k context tokens per step [E006]. Source: http://127.0.0.1:8765/articles/redis-state-overview.html, lines 15-16.

### 2. Keeping the full conversation history in context
The simplest state store is the prompt itself: every turn is replayed. In a test with 3 long-running tasks, teams measured resume success of 59 percent and an average of 54k context tokens per step [E007]. Source: http://127.0.0.1:8765/articles/full-context-history-overview.html, lines 15-16.

### 3. Rolling summaries as agent memory
Older turns are periodically replaced by a model-written summary. In a test with 120 long-running tasks, teams measured resume success of 86 percent and an average of 58k context tokens per step [E008]. Source: http://127.0.0.1:8765/articles/rolling-summaries-overview.html, lines 15-16.

### 4. SQLite checkpointing for single-process agents
The graph state is serialized after each step into a local SQLite file. In a test with 120 long-running tasks, teams measured resume success of 74 percent and an average of 43k context tokens per step [E009]. Source: http://127.0.0.1:8765/articles/sqlite-checkpoints-overview.html, lines 15-16.

### 5. CRDTs for shared multi-agent state
Conflict-free replicated data types merge concurrent updates from several agents. In a test with 3 long-running tasks, teams measured resume success of 92 percent and an average of 7k context tokens per step [E010]. Source: http://127.0.0.1:8765/articles/crdt-shared-state-overview.html, lines 15-16.

## Side-by-Side Comparison of Limitations

| Approach | Limitation 1 | Limitation 2 | Limitation 3 | Unverified Claim |
|---|---|---|---|---|
| Redis ephemeral state | Data loss on crash without AOF persistence [E001] | Memory cost for large histories [E001] | TTL expiry can silently drop state [E001] | Guarantees exactly-once tool effects; no public benchmark supports this yet [E001] |
| Full conversation history | Cost grows linearly with every turn [E002] | History eventually exceeds the context window [E002] | Irrelevant turns dilute attention [E002] | Guarantees exactly-once tool effects; no public benchmark supports this yet [E002] |
| Rolling summaries | Details dropped by a summary cannot be recovered [E003] | Summaries can introduce hallucinated facts [E003] | Each summarization call costs tokens [E003] | Scales to thousands of concurrent agents; no public benchmark supports this yet [E003] |
| SQLite checkpointing | Single writer limits concurrency [E004] | Local file is lost with the machine [E004] | Checkpoints alone do not give exactly-once side effects [E004] | Eliminates context overflow; no public benchmark supports this yet [E004] |
| CRDTs | Limited data types [E005] | Metadata overhead [E005] | Semantic conflicts are not resolved [E005] | Scales to thousands of concurrent agents; no public benchmark supports this yet [E005] |

## What Remains Unverified

The following claims appear in the source articles but are explicitly flagged as unverified, with no public benchmark supporting them:

1. **Redis**: guarantees exactly-once tool effects [E001, line 26]
2. **Full conversation history**: guarantees exactly-once tool effects [E002, line 26]
3. **Rolling summaries**: scales to thousands of concurrent agents [E003, line 25]
4. **SQLite checkpointing**: eliminates context overflow [E004, line 24]
5. **CRDTs**: scales to thousands of concurrent agents [E005, line 24]

Additionally, the measured resume-success and token-per-step figures come from the overview articles themselves and have not been independently reproduced. The articles reference "teams" and "tests" without naming specific studies or providing methodology details, so these figures should be treated as illustrative rather than independently verified.

## Sources

All five sources were fetched in full (not search snippets):

1. http://127.0.0.1:8765/articles/redis-state-overview.html — data/web/127.0.0.1-8765/redis-for-fast-ephemeral-agent-state-overview-u-51d95895.md
2. http://127.0.0.1:8765/articles/full-context-history-overview.html — data/web/127.0.0.1-8765/keeping-the-full-conversation-history-in-context-o-u-86280246.md
3. http://127.0.0.1:8765/articles/rolling-summaries-overview.html — data/web/127.0.0.1-8765/rolling-summaries-as-agent-memory-overview-u-04501c64.md
4. http://127.0.0.1:8765/articles/sqlite-checkpoints-overview.html — data/web/127.0.0.1-8765/sqlite-checkpointing-for-single-process-agents-ove-u-2a22a923.md
5. http://127.0.0.1:8765/articles/crdt-shared-state-overview.html — data/web/127.0.0.1-8765/crdts-for-shared-multi-agent-state-overview-u-ac538d3b.md
