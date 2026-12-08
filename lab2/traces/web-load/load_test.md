# Web load test (fixture search + fixture HTTP server, no LLM)

## full

- limits: ['max_search_calls=12', 'max_http_requests=200', 'http_timeout_s=3', 'backoff_base_s=0.2']
- queries issued: 10 (search calls charged 10, cache hits 1)
- discovered unique URLs: 52; queue: {'done': 48, 'error': 4}
- HTTP requests charged 64 = server log 64; retries 6, redirects 7, bytes 1615089, fetch cache hits 5

| op | target | ok/cached | requests | redirects | retries | truncated | error |
|---|---|---|---|---|---|---|---|
| fetch | //127.0.0.1:50484/articles/crdt-shared-state-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | p://127.0.0.1:50484/articles/episodic-memory-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | 0.1:50484/articles/object-storage-artifacts-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:50484/articles/filesystem-memory-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | ://127.0.0.1:50484/articles/episodic-memory-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:50484/articles/key-value-scratchpad-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/redis-state-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | 7.0.0.1:50484/articles/full-context-history-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | tp://127.0.0.1:50484/articles/knowledge-graphs-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/old/durable-execution | True | 2 | 1 | 0 | False |  |
| fetch | 127.0.0.1:50484/articles/sqlite-checkpoints-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | p://127.0.0.1:50484/articles/durable-execution-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/redis-state-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:50484/articles/durable-execution-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | p://127.0.0.1:50484/articles/event-sourcing-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:50484/articles/sqlite-checkpoints-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | ttp://127.0.0.1:50484/articles/agent-state-in-the-cloud.html | False | 3 | None | 2 | None | HTTP_ERROR |
| fetch | p://127.0.0.1:50484/articles/filesystem-memory-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | 27.0.0.1:50484/articles/full-context-history-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/redis-state-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/event-sourcing-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/removed-post.html | False | 1 | None | 0 | None | HTTP_ERROR |
| fetch | http://127.0.0.1:50484/loop/a | False | 6 | None | 0 | None | TOO_MANY_REDIRECTS |
| fetch | /127.0.0.1:50484/articles/rolling-summaries-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | tp://127.0.0.1:50484/articles/vector-memory-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | .0.0.1:50484/articles/object-storage-artifacts-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/slow-mirror.html | False | 3 | None | 2 | None | TIMEOUT |
| fetch | //127.0.0.1:50484/articles/filesystem-memory-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/task-ledgers-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/vector-memory-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/task-ledgers-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:50484/articles/full-context-history-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | tp://127.0.0.1:50484/articles/event-sourcing-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/full-benchmark-dump.html | True | 1 | 0 | 0 | True |  |
| fetch | .0.1:50484/articles/object-storage-artifacts-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | //127.0.0.1:50484/articles/durable-execution-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:50484/articles/crdt-shared-state-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | 7.0.0.1:50484/articles/key-value-scratchpad-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | //127.0.0.1:50484/articles/rolling-summaries-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | ://127.0.0.1:50484/articles/knowledge-graphs-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:50484/articles/postgres-checkpoints-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | 7.0.0.1:50484/articles/postgres-checkpoints-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | ttp://127.0.0.1:50484/articles/task-ledgers-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | 27.0.0.1:50484/articles/key-value-scratchpad-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:50484/articles/flaky-crdt-notes.html | True | 3 | 0 | 2 | False |  |
| fetch | ttp://127.0.0.1:50484/articles/vector-memory-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | p://127.0.0.1:50484/articles/crdt-shared-state-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | p://127.0.0.1:50484/articles/rolling-summaries-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | //127.0.0.1:50484/articles/knowledge-graphs-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | 27.0.0.1:50484/articles/postgres-checkpoints-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | ://127.0.0.1:50484/articles/sqlite-checkpoints-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | ttp://127.0.0.1:50484/articles/episodic-memory-overview.html | True | 1 | 0 | 0 | False |  |
| refetch | u-01e1eab3 | True |  |  |  |  |  |
| refetch | u-03e7d2db | True |  |  |  |  |  |
| refetch | u-0513cae5 | True |  |  |  |  |  |
| refetch | u-08778e08 | True |  |  |  |  |  |
| refetch | u-097ed6ab | True |  |  |  |  |  |

## low-http-budget

- limits: ['max_search_calls=12', 'max_http_requests=10', 'http_timeout_s=3', 'backoff_base_s=0.2']
- queries issued: 10 (search calls charged 10, cache hits 1)
- discovered unique URLs: 52; queue: {'done': 6, 'error': 2, 'selected': 44}
- HTTP requests charged 10 = server log 10; retries 2, redirects 0, bytes 14427, fetch cache hits 4

| op | target | ok/cached | requests | redirects | retries | truncated | error |
|---|---|---|---|---|---|---|---|
| fetch | 27.0.0.1:49555/articles/key-value-scratchpad-benchmarks.html | True | 1 | 0 | 0 | False |  |
| fetch | ttp://127.0.0.1:49555/articles/agent-state-in-the-cloud.html | False | 3 | None | 2 | None | HTTP_ERROR |
| fetch | http://127.0.0.1:49555/articles/redis-state-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | ://127.0.0.1:49555/articles/sqlite-checkpoints-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:49555/articles/rolling-summaries-limitations.html | True | 1 | 0 | 0 | False |  |
| fetch | http://127.0.0.1:49555/articles/removed-post.html | False | 1 | None | 0 | None | HTTP_ERROR |
| fetch | p://127.0.0.1:49555/articles/durable-execution-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | /127.0.0.1:49555/articles/postgres-checkpoints-overview.html | True | 1 | 0 | 0 | False |  |
| fetch | ://127.0.0.1:49555/articles/knowledge-graphs-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | /127.0.0.1:49555/articles/filesystem-memory-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | /127.0.0.1:49555/articles/sqlite-checkpoints-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/task-ledgers-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | tp://127.0.0.1:49555/articles/knowledge-graphs-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | //127.0.0.1:49555/articles/rolling-summaries-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | //127.0.0.1:49555/articles/crdt-shared-state-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/redis-state-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | ttp://127.0.0.1:49555/articles/task-ledgers-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | p://127.0.0.1:49555/articles/filesystem-memory-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | ://127.0.0.1:49555/articles/episodic-memory-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | /127.0.0.1:49555/articles/key-value-scratchpad-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | 27.0.0.1:49555/articles/full-context-history-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | 0.1:49555/articles/object-storage-artifacts-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | p://127.0.0.1:49555/articles/episodic-memory-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/redis-state-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/loop/a | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | p://127.0.0.1:49555/articles/crdt-shared-state-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | ttp://127.0.0.1:49555/articles/vector-memory-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | //127.0.0.1:49555/articles/knowledge-graphs-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | 7.0.0.1:49555/articles/key-value-scratchpad-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | 7.0.0.1:49555/articles/full-context-history-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/event-sourcing-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/vector-memory-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | /127.0.0.1:49555/articles/crdt-shared-state-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/task-ledgers-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | tp://127.0.0.1:49555/articles/vector-memory-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | 27.0.0.1:49555/articles/postgres-checkpoints-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | p://127.0.0.1:49555/articles/rolling-summaries-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | 7.0.0.1:49555/articles/postgres-checkpoints-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | /127.0.0.1:49555/articles/full-context-history-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | //127.0.0.1:49555/articles/durable-execution-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | .0.1:49555/articles/object-storage-artifacts-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/full-benchmark-dump.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | .0.0.1:49555/articles/object-storage-artifacts-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | ttp://127.0.0.1:49555/articles/episodic-memory-overview.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | 127.0.0.1:49555/articles/sqlite-checkpoints-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | /127.0.0.1:49555/articles/durable-execution-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/old/durable-execution | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | tp://127.0.0.1:49555/articles/event-sourcing-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | //127.0.0.1:49555/articles/filesystem-memory-benchmarks.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | p://127.0.0.1:49555/articles/event-sourcing-limitations.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/slow-mirror.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| fetch | http://127.0.0.1:49555/articles/flaky-crdt-notes.html | False | 0 | None | None | None | BUDGET_EXHAUSTED |
| refetch | u-002cbec9 | True |  |  |  |  |  |
| refetch | u-00da0746 | None |  |  |  |  | ALREADY_FAILED |
| refetch | u-0367c655 | True |  |  |  |  |  |
| refetch | u-0e367a43 | True |  |  |  |  |  |
| refetch | u-0ed36c00 | True |  |  |  |  |  |
