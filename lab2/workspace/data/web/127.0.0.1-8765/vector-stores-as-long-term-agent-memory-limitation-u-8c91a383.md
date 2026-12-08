# Vector stores as long-term agent memory — limitations

Source-URL: http://127.0.0.1:8765/articles/vector-memory-limitations.html
Final-URL: http://127.0.0.1:8765/articles/vector-memory-limitations.html
HTTP-Status: 200
Raw-Artifact: art-bbe13049b3349854
Raw-SHA256: sha256:cdf700214e83764c4dd950a41b9ef54b54323d2141677cf26b037c7f56243dda
Truncated: false
Discovered-By: query #2

---

Vector stores as long-term agent memory — limitations
# Vector stores as long-term agent memory (limitations)
This limitations article discusses vector stores as long-term agent memory. In this approach past observations are embedded and retrieved by similarity.
In a test with 3 long-running tasks, teams measured resume success of 66 percent and an average of 11k context tokens per step. The authors argue that past observations are embedded and retrieved by similarity works best when combined with key-value scratchpads for agent state.
In a test with 5 long-running tasks, teams measured resume success of 55 percent and an average of 33k context tokens per step. The authors argue that past observations are embedded and retrieved by similarity works best when combined with crdts for shared multi-agent state.
In a test with 120 long-running tasks, teams measured resume success of 66 percent and an average of 18k context tokens per step. The authors argue that past observations are embedded and retrieved by similarity works best when combined with sqlite checkpointing for single-process agents.

## Limitations
Similar but wrong memories are retrieved.
No notion of recency or supersession.
Embedding drift after model upgrades.
Unverified claim: Vector stores as long-term agent memory scales to thousands of concurrent agents; no public benchmark supports this yet.

## Related
Object storage for large agent artifacts (benchmarks)
File-system memory and artifact offloading (limitations)
PostgreSQL checkpointers for production agents (overview)
