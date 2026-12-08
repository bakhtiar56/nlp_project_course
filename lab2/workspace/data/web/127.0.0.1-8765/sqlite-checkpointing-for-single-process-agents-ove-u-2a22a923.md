# SQLite checkpointing for single-process agents — overview

Source-URL: http://127.0.0.1:8765/articles/sqlite-checkpoints-overview.html
Final-URL: http://127.0.0.1:8765/articles/sqlite-checkpoints-overview.html
HTTP-Status: 200
Raw-Artifact: art-0f76ba5f2b7da27d
Raw-SHA256: sha256:b052f1aa83278382a98b5a0f950b2cebb87dbfd70086537f60f45a9b316dca6b
Truncated: false
Discovered-By: query #5

---

SQLite checkpointing for single-process agents — overview
# SQLite checkpointing for single-process agents (overview)
This overview article discusses sqlite checkpointing for single-process agents. In this approach the graph state is serialized after each step into a local SQLite file.
In a test with 120 long-running tasks, teams measured resume success of 74 percent and an average of 43k context tokens per step. The authors argue that the graph state is serialized after each step into a local SQLite file works best when combined with crdts for shared multi-agent state.
In a test with 3 long-running tasks, teams measured resume success of 99 percent and an average of 56k context tokens per step. The authors argue that the graph state is serialized after each step into a local SQLite file works best when combined with sqlite checkpointing for single-process agents.
In a test with 120 long-running tasks, teams measured resume success of 78 percent and an average of 60k context tokens per step. The authors argue that the graph state is serialized after each step into a local SQLite file works best when combined with vector stores as long-term agent memory.

## Limitations
Single writer limits concurrency.
Local file is lost with the machine.
Checkpoints alone do not give exactly-once side effects.
Unverified claim: SQLite checkpointing for single-process agents eliminates context overflow; no public benchmark supports this yet.

## Related
File-system memory and artifact offloading (overview)
Key-value scratchpads for agent state (overview)
Structured task ledgers and progress tracking (benchmarks)
