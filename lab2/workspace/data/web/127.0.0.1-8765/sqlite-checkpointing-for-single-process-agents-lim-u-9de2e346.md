# SQLite checkpointing for single-process agents — limitations

Source-URL: http://127.0.0.1:8765/articles/sqlite-checkpoints-limitations.html
Final-URL: http://127.0.0.1:8765/articles/sqlite-checkpoints-limitations.html
HTTP-Status: 200
Raw-Artifact: art-446a59ff68ade972
Raw-SHA256: sha256:90295f8b06c1ffab63ea9a999f5d14a9accf079880a08ec7765537aeb05fcfc2
Truncated: false
Discovered-By: query #1

---

SQLite checkpointing for single-process agents — limitations
# SQLite checkpointing for single-process agents (limitations)
This limitations article discusses sqlite checkpointing for single-process agents. In this approach the graph state is serialized after each step into a local SQLite file.
In a test with 5 long-running tasks, teams measured resume success of 94 percent and an average of 53k context tokens per step. The authors argue that the graph state is serialized after each step into a local SQLite file works best when combined with durable execution engines for agent workflows.
In a test with 5 long-running tasks, teams measured resume success of 70 percent and an average of 54k context tokens per step. The authors argue that the graph state is serialized after each step into a local SQLite file works best when combined with redis for fast ephemeral agent state.
In a test with 5 long-running tasks, teams measured resume success of 67 percent and an average of 35k context tokens per step. The authors argue that the graph state is serialized after each step into a local SQLite file works best when combined with event sourcing for agent runs.
In a test with 12 long-running tasks, teams measured resume success of 56 percent and an average of 3k context tokens per step. The authors argue that the graph state is serialized after each step into a local SQLite file works best when combined with durable execution engines for agent workflows.

## Limitations
Single writer limits concurrency.
Local file is lost with the machine.
Checkpoints alone do not give exactly-once side effects.
Unverified claim: SQLite checkpointing for single-process agents eliminates context overflow; no public benchmark supports this yet.

## Related
PostgreSQL checkpointers for production agents (overview)
Structured task ledgers and progress tracking (benchmarks)
Structured task ledgers and progress tracking (overview)
