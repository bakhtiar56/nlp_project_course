# PostgreSQL checkpointers for production agents — overview

Source-URL: http://127.0.0.1:8765/articles/postgres-checkpoints-overview.html
Final-URL: http://127.0.0.1:8765/articles/postgres-checkpoints-overview.html
HTTP-Status: 200
Raw-Artifact: art-12222f573610a2aa
Raw-SHA256: sha256:286fea4988411b541d10a8bc4102a2208c45fa51799cc97e6a5d3387ab8ab11c
Truncated: false
Discovered-By: query #1

---

PostgreSQL checkpointers for production agents — overview
# PostgreSQL checkpointers for production agents (overview)
This overview article discusses postgresql checkpointers for production agents. In this approach a relational database stores checkpoints for many threads and workers.
In a test with 3 long-running tasks, teams measured resume success of 79 percent and an average of 52k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with structured task ledgers and progress tracking.
In a test with 5 long-running tasks, teams measured resume success of 85 percent and an average of 58k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with vector stores as long-term agent memory.
In a test with 40 long-running tasks, teams measured resume success of 95 percent and an average of 23k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with rolling summaries as agent memory.
In a test with 40 long-running tasks, teams measured resume success of 84 percent and an average of 27k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with structured task ledgers and progress tracking.
In a test with 3 long-running tasks, teams measured resume success of 65 percent and an average of 12k context tokens per step. The authors argue that a relational database stores checkpoints for many threads and workers works best when combined with vector stores as long-term agent memory.

## Limitations
Operational overhead of a database.
Large states make writes slow.
Schema migrations across agent versions.
Unverified claim: PostgreSQL checkpointers for production agents scales to thousands of concurrent agents; no public benchmark supports this yet.

## Related
Event sourcing for agent runs (benchmarks)
Object storage for large agent artifacts (overview)
Rolling summaries as agent memory (benchmarks)
