# Rolling summaries as agent memory — overview

Source-URL: http://127.0.0.1:8765/articles/rolling-summaries-overview.html
Final-URL: http://127.0.0.1:8765/articles/rolling-summaries-overview.html
HTTP-Status: 200
Raw-Artifact: art-81537e8b643228c3
Raw-SHA256: sha256:c1a16062f30aaa5b831b8651f27543bbe906875d4517d8233240929ded1d6869
Truncated: false
Discovered-By: query #4

---

Rolling summaries as agent memory — overview
# Rolling summaries as agent memory (overview)
This overview article discusses rolling summaries as agent memory. In this approach older turns are periodically replaced by a model-written summary.
In a test with 120 long-running tasks, teams measured resume success of 86 percent and an average of 58k context tokens per step. The authors argue that older turns are periodically replaced by a model-written summary works best when combined with postgresql checkpointers for production agents.
In a test with 40 long-running tasks, teams measured resume success of 73 percent and an average of 40k context tokens per step. The authors argue that older turns are periodically replaced by a model-written summary works best when combined with rolling summaries as agent memory.
In a test with 3 long-running tasks, teams measured resume success of 87 percent and an average of 28k context tokens per step. The authors argue that older turns are periodically replaced by a model-written summary works best when combined with vector stores as long-term agent memory.
In a test with 12 long-running tasks, teams measured resume success of 64 percent and an average of 33k context tokens per step. The authors argue that older turns are periodically replaced by a model-written summary works best when combined with redis for fast ephemeral agent state.

## Limitations
Details dropped by a summary cannot be recovered.
Summaries can introduce hallucinated facts.
Each summarization call costs tokens.
Unverified claim: Rolling summaries as agent memory scales to thousands of concurrent agents; no public benchmark supports this yet.

## Related
PostgreSQL checkpointers for production agents (limitations)
Vector stores as long-term agent memory (overview)
Durable execution engines for agent workflows (limitations)
