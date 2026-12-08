# Vector stores as long-term agent memory — overview

Source-URL: http://127.0.0.1:8765/articles/vector-memory-overview.html
Final-URL: http://127.0.0.1:8765/articles/vector-memory-overview.html
HTTP-Status: 200
Raw-Artifact: art-33c53e6549ce51d6
Raw-SHA256: sha256:14484d653678994f5e2d19ac2c1067ea2b892cae7ab9ac638714c6e4c19c6a8b
Truncated: false
Discovered-By: query #2

---

Vector stores as long-term agent memory — overview
# Vector stores as long-term agent memory (overview)
This overview article discusses vector stores as long-term agent memory. In this approach past observations are embedded and retrieved by similarity.
In a test with 5 long-running tasks, teams measured resume success of 83 percent and an average of 27k context tokens per step. The authors argue that past observations are embedded and retrieved by similarity works best when combined with file-system memory and artifact offloading.
In a test with 12 long-running tasks, teams measured resume success of 63 percent and an average of 54k context tokens per step. The authors argue that past observations are embedded and retrieved by similarity works best when combined with redis for fast ephemeral agent state.
In a test with 120 long-running tasks, teams measured resume success of 72 percent and an average of 47k context tokens per step. The authors argue that past observations are embedded and retrieved by similarity works best when combined with redis for fast ephemeral agent state.

## Limitations
Similar but wrong memories are retrieved.
No notion of recency or supersession.
Embedding drift after model upgrades.
Unverified claim: Vector stores as long-term agent memory eliminates context overflow; no public benchmark supports this yet.

## Related
PostgreSQL checkpointers for production agents (limitations)
File-system memory and artifact offloading (benchmarks)
Episodic memory of past tasks (benchmarks)
