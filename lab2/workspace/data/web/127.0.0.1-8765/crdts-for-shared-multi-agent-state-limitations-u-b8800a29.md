# CRDTs for shared multi-agent state — limitations

Source-URL: http://127.0.0.1:8765/articles/crdt-shared-state-limitations.html
Final-URL: http://127.0.0.1:8765/articles/crdt-shared-state-limitations.html
HTTP-Status: 200
Raw-Artifact: art-d374e7a55f955174
Raw-SHA256: sha256:55f407a9bfe3239db88c7d12f3d2dd5f5ba2574487c31e2b8323dcc825aa2dd1
Truncated: false
Discovered-By: query #1

---

CRDTs for shared multi-agent state — limitations
# CRDTs for shared multi-agent state (limitations)
This limitations article discusses crdts for shared multi-agent state. In this approach conflict-free replicated data types merge concurrent updates from several agents.
In a test with 40 long-running tasks, teams measured resume success of 56 percent and an average of 12k context tokens per step. The authors argue that conflict-free replicated data types merge concurrent updates from several agents works best when combined with keeping the full conversation history in context.
In a test with 40 long-running tasks, teams measured resume success of 98 percent and an average of 30k context tokens per step. The authors argue that conflict-free replicated data types merge concurrent updates from several agents works best when combined with redis for fast ephemeral agent state.
In a test with 12 long-running tasks, teams measured resume success of 64 percent and an average of 28k context tokens per step. The authors argue that conflict-free replicated data types merge concurrent updates from several agents works best when combined with postgresql checkpointers for production agents.
In a test with 40 long-running tasks, teams measured resume success of 75 percent and an average of 9k context tokens per step. The authors argue that conflict-free replicated data types merge concurrent updates from several agents works best when combined with crdts for shared multi-agent state.

## Limitations
Limited data types.
Metadata overhead.
Semantic conflicts are not resolved.
Unverified claim: CRDTs for shared multi-agent state eliminates context overflow; no public benchmark supports this yet.

## Related
Event sourcing for agent runs (benchmarks)
SQLite checkpointing for single-process agents (benchmarks)
Episodic memory of past tasks (limitations)
