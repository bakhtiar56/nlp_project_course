# CRDTs for shared multi-agent state — overview

Source-URL: http://127.0.0.1:8765/articles/crdt-shared-state-overview.html
Final-URL: http://127.0.0.1:8765/articles/crdt-shared-state-overview.html
HTTP-Status: 200
Raw-Artifact: art-5407b608d19c5a93
Raw-SHA256: sha256:aa8a9ce0fa8d5f393ec25d07308f7edacd9541d05dbac51590d17601c57f1c72
Truncated: false
Discovered-By: query #5

---

CRDTs for shared multi-agent state — overview
# CRDTs for shared multi-agent state (overview)
This overview article discusses crdts for shared multi-agent state. In this approach conflict-free replicated data types merge concurrent updates from several agents.
In a test with 3 long-running tasks, teams measured resume success of 92 percent and an average of 7k context tokens per step. The authors argue that conflict-free replicated data types merge concurrent updates from several agents works best when combined with vector stores as long-term agent memory.
In a test with 120 long-running tasks, teams measured resume success of 71 percent and an average of 25k context tokens per step. The authors argue that conflict-free replicated data types merge concurrent updates from several agents works best when combined with vector stores as long-term agent memory.
In a test with 120 long-running tasks, teams measured resume success of 95 percent and an average of 34k context tokens per step. The authors argue that conflict-free replicated data types merge concurrent updates from several agents works best when combined with sqlite checkpointing for single-process agents.

## Limitations
Limited data types.
Metadata overhead.
Semantic conflicts are not resolved.
Unverified claim: CRDTs for shared multi-agent state scales to thousands of concurrent agents; no public benchmark supports this yet.

## Related
PostgreSQL checkpointers for production agents (benchmarks)
File-system memory and artifact offloading (overview)
SQLite checkpointing for single-process agents (limitations)
