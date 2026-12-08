# Keeping the full conversation history in context — overview

Source-URL: http://127.0.0.1:8765/articles/full-context-history-overview.html
Final-URL: http://127.0.0.1:8765/articles/full-context-history-overview.html
HTTP-Status: 200
Raw-Artifact: art-a4116a579ee22478
Raw-SHA256: sha256:c75de21f5caf4a839baf7272e86ea37ce27e6c92a696ab7ec5d44842bebd440b
Truncated: false
Discovered-By: query #4

---

Keeping the full conversation history in context — overview
# Keeping the full conversation history in context (overview)
This overview article discusses keeping the full conversation history in context. In this approach the simplest state store is the prompt itself: every turn is replayed.
In a test with 3 long-running tasks, teams measured resume success of 59 percent and an average of 54k context tokens per step. The authors argue that the simplest state store is the prompt itself: every turn is replayed works best when combined with file-system memory and artifact offloading.
In a test with 3 long-running tasks, teams measured resume success of 78 percent and an average of 39k context tokens per step. The authors argue that the simplest state store is the prompt itself: every turn is replayed works best when combined with keeping the full conversation history in context.
In a test with 120 long-running tasks, teams measured resume success of 68 percent and an average of 4k context tokens per step. The authors argue that the simplest state store is the prompt itself: every turn is replayed works best when combined with rolling summaries as agent memory.
In a test with 40 long-running tasks, teams measured resume success of 81 percent and an average of 6k context tokens per step. The authors argue that the simplest state store is the prompt itself: every turn is replayed works best when combined with key-value scratchpads for agent state.
In a test with 3 long-running tasks, teams measured resume success of 90 percent and an average of 29k context tokens per step. The authors argue that the simplest state store is the prompt itself: every turn is replayed works best when combined with keeping the full conversation history in context.

## Limitations
Cost grows linearly with every turn.
The history eventually exceeds the context window.
Irrelevant turns dilute attention.
Unverified claim: Keeping the full conversation history in context guarantees exactly-once tool effects; no public benchmark supports this yet.

## Related
Event sourcing for agent runs (overview)
Key-value scratchpads for agent state (limitations)
File-system memory and artifact offloading (benchmarks)
