# Redis for fast ephemeral agent state — overview

Source-URL: http://127.0.0.1:8765/articles/redis-state-overview.html
Final-URL: http://127.0.0.1:8765/articles/redis-state-overview.html
HTTP-Status: 200
Raw-Artifact: art-2652130ab89885ca
Raw-SHA256: sha256:8ed740793bcc2b79813b390cc67fb6bee0e1e61675123b5f2fd60cc101f2a018
Truncated: false
Discovered-By: query #4

---

Redis for fast ephemeral agent state — overview
# Redis for fast ephemeral agent state (overview)
This overview article discusses redis for fast ephemeral agent state. In this approach in-memory keys hold the working state with optional persistence.
In a test with 5 long-running tasks, teams measured resume success of 88 percent and an average of 34k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with keeping the full conversation history in context.
In a test with 40 long-running tasks, teams measured resume success of 66 percent and an average of 40k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with keeping the full conversation history in context.
In a test with 5 long-running tasks, teams measured resume success of 66 percent and an average of 11k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with event sourcing for agent runs.
In a test with 120 long-running tasks, teams measured resume success of 62 percent and an average of 37k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with keeping the full conversation history in context.
In a test with 12 long-running tasks, teams measured resume success of 98 percent and an average of 35k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with file-system memory and artifact offloading.

## Limitations
Data loss on crash without AOF persistence.
Memory cost for large histories.
TTL expiry can silently drop state.
Unverified claim: Redis for fast ephemeral agent state guarantees exactly-once tool effects; no public benchmark supports this yet.

## Related
Knowledge graphs as structured agent memory (overview)
Structured task ledgers and progress tracking (overview)
Vector stores as long-term agent memory (benchmarks)
