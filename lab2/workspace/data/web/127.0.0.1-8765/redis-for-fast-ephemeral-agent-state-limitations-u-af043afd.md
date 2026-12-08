# Redis for fast ephemeral agent state — limitations

Source-URL: http://127.0.0.1:8765/articles/redis-state-limitations.html
Final-URL: http://127.0.0.1:8765/articles/redis-state-limitations.html
HTTP-Status: 200
Raw-Artifact: art-0ec1bd84020120a0
Raw-SHA256: sha256:def0de504c526095bdbd8dcec924ebd6014f97e8967ddaa878346822832d80a1
Truncated: false
Discovered-By: query #2

---

Redis for fast ephemeral agent state — limitations
# Redis for fast ephemeral agent state (limitations)
This limitations article discusses redis for fast ephemeral agent state. In this approach in-memory keys hold the working state with optional persistence.
In a test with 5 long-running tasks, teams measured resume success of 67 percent and an average of 19k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with keeping the full conversation history in context.
In a test with 3 long-running tasks, teams measured resume success of 87 percent and an average of 30k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with file-system memory and artifact offloading.
In a test with 3 long-running tasks, teams measured resume success of 59 percent and an average of 30k context tokens per step. The authors argue that in-memory keys hold the working state with optional persistence works best when combined with postgresql checkpointers for production agents.

## Limitations
Data loss on crash without AOF persistence.
Memory cost for large histories.
TTL expiry can silently drop state.
Unverified claim: Redis for fast ephemeral agent state guarantees exactly-once tool effects; no public benchmark supports this yet.

## Related
Episodic memory of past tasks (limitations)
Vector stores as long-term agent memory (overview)
Durable execution engines for agent workflows (overview)
