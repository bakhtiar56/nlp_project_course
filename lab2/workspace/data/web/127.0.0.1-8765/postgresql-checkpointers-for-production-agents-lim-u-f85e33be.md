# PostgreSQL checkpointers for production agents — limitations

Source-URL: http://127.0.0.1:8765/articles/postgres-checkpoints-limitations.html
Final-URL: http://127.0.0.1:8765/articles/postgres-checkpoints-limitations.html
HTTP-Status: 200
Raw-Artifact: art-272707bc5cc0d885
Raw-SHA256: sha256:73772b37bc4af8b799c39f58f9942a82a31daf19d2a6a6f0030cf04f3ebe33e5
Truncated: false
Discovered-By: query #1

---

PostgreSQL checkpointers for production agents — limitations
# PostgreSQL checkpointers for production agents (limitations)
This limitations article discusses postgresql checkpointers for production agents. In this approach a relational database stores checkpoints for many threads and workers.
In a test with 5 long-running tasks, teams measured resume success of 94 percent and an average of 54k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with knowledge graphs as structured agent memory.
In a test with 40 long-running tasks, teams measured resume success of 97 percent and an average of 24k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with vector stores as long-term agent memory.
In a test with 120 long-running tasks, teams measured resume success of 90 percent and an average of 10k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with keeping the full conversation history in context.
In a test with 3 long-running tasks, teams measured resume success of 96 percent and an average of 8k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with file-system memory and artifact offloading.
In a test with 5 long-running tasks, teams measured resume success of 82 percent and an average of 57k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with key-value scratchpads for agent state.

## Limitations
Operational overhead of a database.
Large states make writes slow.
Schema migrations across agent versions.
Unverified claim: PostgreSQL checkpointers for production agents scales to thousands of concurrent agents; no public benchmark supports this yet.

## Related
Key-value scratchpads for agent state (overview)
Durable execution engines for agent workflows (benchmarks)
Episodic memory of past tasks (overview)
