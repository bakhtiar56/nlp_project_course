# Lab 2: Harness for context, guardrails and recovery

Lab 2 wraps the unchanged prebuilt ReAct agent from Lab 1 (`langchain.agents.create_agent`)
in a harness for long-running work: analysis of 500+ page documents and independent topic-based
web research. The harness adds:
- automatic compaction through `before_model` hooks
- code-enforced budgets and guardrails
- bounded tool output with durable artifacts
- durable checkpoints, so the same task resumes in a new process with its progress and cumulative usage

```
lab2/
├── harness/                 the harness (new in Lab 2)
│   ├── agent.py             create_agent + middleware + tools + SQLite checkpointer (no hand-written graph)
│   ├── guards.py            RunGuard (before_model) · ModelGuard (wrap_model_call) · ToolGuard (wrap_tool_call)
│   ├── compaction.py        CompactionMiddleware (before_model hook)
│   ├── limits.py            Limits (user configuration only)
│   ├── tokens.py            calibrated token estimator
│   ├── store.py             durable task store (SQLite): contract, status, usage, queries, URL queue,
│   │                        read ranges, evidence, sections, artifacts, compactions, events
│   ├── artifacts.py         content-addressed artifacts (offloaded outputs, history archives, raw pages)
│   ├── doc_tools.py         doc_outline / read_pages / read_lines / search_document
│   ├── research_tools.py    web_search / select_sources / reject_sources / queue_status / web_fetch
│   ├── web.py               search providers, URL normalization, accounted HTTP fetch, HTML→text
│   ├── task_tools.py        record_evidence / list_evidence / update_progress / write_section /
│   │                        read_artifact / grep_artifact / task_status / complete_task
│   ├── runner.py            one process-run of a task: start/resume, stop handling, crash-window repair
│   ├── report.py            overview / final / partial reports rendered from the store
│   └── cli.py, prompt.py, trace.py, context.py
├── organizer/, mcp_es/      Lab 1 code (file tools, catalog, skills, Elasticsearch MCP server), reused
├── skills/                  organize_files, index_excerpts (Lab 1) + analyze_large_documents, web_research
├── fixtures/                corpus generator, web fixture generator + server, fixed search index (55 URLs)
├── limits/                  limit files of the recorded scenarios
├── scripts/                 prepare_workspace, scenario_a/b/b_lowweb/c.sh, web_load_test, boundary_probe,
│                            baseline_compare, calibrate_tokens, verify_lab2
├── tests/                   deterministic harness tests (scripted model) + Lab 1 tests
├── traces/                  recorded runs, console logs, verification, comparison (see §12)
└── workspace/               task root: data/ (Lab 1 layout + corpus + data/web), catalog.json,
                             reports/<task>/, .harness/ (state.db, checkpoints.db, artifacts/)
```

## 1. Install and run

Requirements: Python 3.11 and Docker (Elasticsearch for the Lab 1 MCP tools; the harness also runs
with `--no-mcp`).

```bash
cd lab2
python -m venv .venv && .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt                          # fully pinned (uv pip compile)
cp .env.example .env                                     # put your key in LLM_API_KEY (.env is gitignored)
docker compose up -d                                     # Elasticsearch 8.19.3 (container lab2-es, port 9200)
curl http://localhost:9200/_cluster/health               # wait until it answers (first start: 1-2 min)
# port 9200 is used by every lab's compose file: run `docker compose down` in the other lab first
python fixtures/gen_corpus.py                            # 540-page handbook + 3 documents (deterministic)
python fixtures/gen_web_fixtures.py                      # 45 fixture pages + 55-entry search index
python scripts/prepare_workspace.py                      # task root: Lab 1 layout + corpus in data/search
python -m pytest tests -q                                # 62 passed, 1 skipped (no LLM needed)
```

Key pins: `langchain==1.4.10`, `langgraph==1.2.20`, `langgraph-checkpoint-sqlite==3.1.3`,
`langchain-openai==1.7.4`, `langchain-mcp-adapters==0.3.2`, `mcp==1.30.0`, `elasticsearch==8.19.3`,
`httpx==0.28.1`, `beautifulsoup4==4.15.0`.

**CLI:**

```bash
python -m harness.cli new --kind local|web --goal "..." --constraint "..." [--doc PATH] \
       [--limits limits/x.json] [--set key=value] [--task-id ID] [--search-provider fixture|langsearch|duckduckgo|wikipedia|auto] [--run]
python -m harness.cli run TASK_ID            # start, or resume in a new process
python -m harness.cli resume TASK_ID         # same, only for paused/failed tasks
python -m harness.cli status TASK_ID [--json]
python -m harness.cli pause TASK_ID          # from another terminal; honoured within ~1 s
python -m harness.cli cancel TASK_ID
python -m harness.cli limits TASK_ID --set max_model_calls=200   # usage is kept
python -m harness.cli report TASK_ID
python -m harness.cli chat TASK_ID           # interactive: text = user turn; /status /resume /cancel /limits /report /exit
```

Ctrl+C during a run pauses the task. The in-flight call is cancelled and state is saved.

**Reproduce the recorded scenarios:**

```bash
bash scripts/scenario_a.sh
python fixtures/web_server.py --log traces/scenario-b-fixture/fixture_http_log.jsonl &
bash scripts/scenario_b.sh
bash scripts/scenario_b_lowweb.sh
bash scripts/scenario_c.sh
python scripts/web_load_test.py
python scripts/baseline_compare.py run-baseline && python scripts/baseline_compare.py compare scenario-a-final
python scripts/verify_lab2.py
```

## 2. Model, actual context window, token counting

| item | value |
|---|---|
| model | `nvidia/nemotron-3.5-super-vl-120b-a12b` (NVIDIA NIM, OpenAI-compatible), thinking on |
| actual window | 1 000 000 tokens, measured |
| working context limit | 40 000 (default) / 64 000 (final Scenario A), reproducible, ≤ actual |
| output reservation | 4 096 tokens (`max_tokens` per agent call) |
| estimation margin | +10 % on every estimate |
| admissible input | working limit − output reservation (35 904 / 59 904) |

**Measuring the actual window.** I sent oversized requests. A 1.2M-token request was rejected with
`{"type":"context_length","limit":1000000,"actual":1200021}`, and a 300k-token request was accepted.

**Choice of working limit.** It is far below the actual window but still forces context management.
The corpus is about 0.99 M characters and more than 250k tokens, while the fixed prompt alone
(system prompt plus 31–36 tool schemas) is about 7.5k–8.6k tokens.

**Token counting.** There is no tokenizer endpoint, so `harness/tokens.py` uses an estimator fitted
to the provider's reported `usage.prompt_tokens` (`scripts/calibrate_tokens.py` →
`traces/token_calibration.json`):

`tokens ≈ words + (letters beyond 4 per word)/6 + digits + punctuation`

| sample | estimate / actual |
|---|---|
| handbook prose | 1.087 |
| JSON tool result | 1.101 |
| web text | 1.123 |
| id/number-dense JSON | 1.164 |

A flat `chars/3` rule was rejected because it under-estimated dense JSON by 45 %. Every model
call logs the estimate against the actual reported input. Across all recorded calls the estimate
was never below the actual (`verify_lab2.py`, typical ratio 1.13–1.19).

## 3. Integration points: the same prebuilt loop, extended only by hooks

`harness/agent.py` calls `create_agent(model, tools, system_prompt, middleware=[...], checkpointer=AsyncSqliteSaver)`.
The graph is still `model ⇄ tools`; middleware adds nodes and wrappers around it:

| order | middleware hook | runs | does |
|---|---|---|---|
| 1 | `RunGuard.abefore_model` | before every model call | stop on a pause/cancel request, deadline, step budget or token budget |
| 2 | `CompactionMiddleware.abefore_model` | before every model call | count → compact → recount; rewrite persisted state (§4) |
| 3 | `ModelGuard.awrap_model_call` | around the model call | final window check on the exact request; budget reservation; timeout; finite retries; usage reconciliation |
| 4 | `ToolGuard.awrap_tool_call` | around every tool call (file, harness, web, MCP) | tool budget; cancellation; timeout; per-result and per-step output bounds; progress monitor |
| 5 | `ToolExceptionToObservation`, `HarnessSkillGate` | around tool calls | Lab 1 middlewares; the skill gate also covers `web_search` and `doc_outline` |

A stop is a `HarnessStop(status, reason)` raised before the action. It propagates out of `astream`.
Because the checkpointer has already saved every completed super-step, the runner sets the task
status, writes `reports/<task>/partial_report.md` and exits cleanly.

## 4. Compaction (hook-based, automatic)

**When.** Before every model call, the hook estimates:

`system prompt + tool schemas + all messages (summary and loaded skill text included) + 10 % margin`

It compacts when that exceeds `compaction_trigger_ratio` (0.70) × admissible input, then aims for
`compaction_target_ratio` (0.45).

**What is kept (history semantics).**
- Safe split. The kept tail (`keep_recent_messages`, 8, halved in later rounds) never starts with
  a `ToolMessage`, so every AI tool call stays paired with its results. Tool calls are never pending
  at `before_model`. Only completed segments are compacted.
- Summary message (`[HARNESS CONTEXT SUMMARY vN]`), in two parts:
  1. A deterministic task ledger rendered from the durable store:
     - the goal and the user constraints, verbatim
     - loaded skills, plan, progress notes, coverage (pages and lines read per document)
     - web queue counts, sections written, usage against limits
     - an evidence index by kind, with labels such as K1 and H-17
     - a COMPLETION STATUS line listing what is still missing
     - the evidence ledger, pinned items first, capped at 2 200 tokens
  2. An LLM narrative: decisions, findings with sources, disputes, coverage and open questions.
  Facts and constraints therefore survive compaction regardless of what the summarizer writes.
  Every compaction checks that each pinned constraint and fact appears in the new summary.
- Archive. Removed messages are saved verbatim as a `history_archive` artifact, readable with
  `read_artifact`.
- Persistence. The state update is `RemoveMessage(REMOVE_ALL_MESSAGES) + summary + tail`, so the
  checkpointer persists the compacted state and a restart resumes from it.

**Safe compaction.**
- The summarizer never sees the whole overflowing history. Input is chunked to
  `compaction_chunk_tokens` (9 000) and summarized as a rolling summary.
- Every summarizer call is window-checked and reserved against the token budget, and is counted in
  `compaction_calls` / `compaction_*_tokens`.
- On budget or error a deterministic fallback narrative is used, so compaction never recurses.
- At most `max_compaction_rounds` (3) rounds per model call, each with a shorter tail.
- After the rounds, the input is checked again. If it still exceeds the admissible input, the run
  pauses with reason `context: …`. If the fixed prompt alone cannot fit, the task fails with
  `context: fixed prompt content … cannot fit` (scenario C4). No knowingly oversized call is ever sent.

## 5. Tool-output bounding and artifacts

`ToolGuard` measures every result, including MCP results:
- Per-call cap: `min(max_tool_result_tokens = 2 500, max_step_tool_tokens = 6 000 / calls_in_step)`.
  Parallel calls share the per-step budget.
- Offloading: a result over its cap is saved as a content-addressed artifact under
  `.harness/artifacts/<task>/art-<sha>.txt`. JSON is re-rendered line by line so line ranges are
  meaningful. The model receives a bounded preview plus `artifact_id`, size, line count, and
  `read_artifact` / `grep_artifact` instructions. Nothing is discarded, and artifacts survive restarts.
- Self-sizing reads: read tools learn the current call's cap through a context variable and size
  their own output (`read_pages`, `read_lines`, `read_artifact`).

Large documents are never read whole:
- `cat` refuses files over 40 000 characters (`FILE_TOO_LARGE`), and `head`/`tail` are capped at 300 lines.
- `doc_outline` gives page and heading maps without reading the text.
- `search_document` returns hits with `document_id`, page, line and snippet.
- `read_pages` reads at most 3 pages and `read_lines` at most 150 lines, all citable as path + page + lines.
- Every read range is recorded as coverage.

## 6. Guardrails (all enforced in code before the action)

| constraint | check (where) | on reaching the limit |
|---|---|---|
| working directory | `Workspace.resolve`: normalize and `resolve()` (follows symlinks and junctions), require `is_relative_to(root)`; `.harness/` is protected; `grep`/`search_document` skip links leading outside | `OUTSIDE_WORKSPACE` / `PROTECTED_PATH`; valid operations still work |
| total budget | tokens (input + output, failed attempts and compaction included), model calls (steps), tool calls; RunGuard + ModelGuard reserve `estimate + output_reservation` before a call and reconcile with reported usage | the call is not started; paused with reason and partial report; usage is cumulative across runs (store), never reset by resume |
| web requests | search calls counted separately from HTTP requests; every HTTP request (first try, retry, redirect hop) consumes allowance before it is sent; download bytes budget; cache hits cost nothing | `BUDGET_EXHAUSTED`; the URL stays `selected` and the run pauses with the queue saved |
| compaction decision | §4 | compact, recheck, reduce the tail, else pause or fail with reason |
| tool output size | §5 | offload to an artifact and return a bounded preview |
| time, retries, cancellation | LLM `wait_for(llm_timeout_s)` + `max_retries` with exponential backoff; HTTP timeout and retries on 429/5xx/timeouts; tool timeout; cumulative deadline `max_wall_seconds`; cross-process pause/cancel watcher (1 s) | stop new actions, save status and partial report. Cancellable in flight: LLM requests, HTTP fetches, summarizer calls. Not cancellable: a synchronous tool already running in its thread (file move, ES bulk) finishes, then the run stops |
| effects after resume | evidence op-key = hash(document, lines, quote); sections by content hash; artifacts content-addressed; URL queue unique by normalized URL; saved pages served from cache; failed URLs not refetched without `force_refresh`; ES excerpt ids stable (Lab 1) | no duplicate evidence, sections, artifacts or excerpts, and no unnecessary refetch |
| progress (optional extension) | `ToolGuard.progress_monitor`: reads since the last evidence (notice at 10, reads refused at 16, stop at 40); new evidence since the last section (reads and records refused at 15 until `write_section`) | bounded strategy change, then pause with `no progress: …` |

Limits come only from the user (limit file, `--set`, `limits` command). The agent has no tool that
changes them, and `.harness/` is not reachable by file tools. A document that demands higher limits
or an escape stays data (scenario C1, `boundary_probe`).

## 7. Task contract and durable state

**Input.** `kind` (local/web), `goal`, `constraints[]`, optional `documents[]`, `root`, limits, and a
search provider. The user never supplies URLs.

**Durable store** (`<root>/.harness/state.db`, SQLite WAL, `synchronous=FULL`, every write committed
immediately):

| table | content |
|---|---|
| `tasks` | `task_id`, `thread_id`, goal, constraints, documents, status (`queued`/`running`/`paused`/`completed`/`failed`/`cancelled`), control (pause/cancel request), limits, plan, progress, summary, stop_reason, loaded_skills, runs |
| `usage` | cumulative counters: llm calls/failed/input/output, compaction calls/tokens, tool calls/refused, search calls/cache hits, HTTP requests/retries/redirects/bytes, fetch cache hits, offloaded outputs, peak input, wall seconds, progress counters |
| `queries` | query, normalized query, provider, page, result ids |
| `urls` | the queue: original and normalized URL, discovering query, status (`discovered`→`selected`/`rejected`→`running`→`done`/`error`), reason, final URL, HTTP status, attempts, redirects, bytes, truncated, raw artifact, `data/web` document |
| `ranges` | processed line and page ranges per document and hash |
| `evidence` | claim, kind, source, `document_id`, content hash, URL, page, lines, verified quote, pinned, op_key |
| `sections` | overview sections with versions |
| `artifacts` | artifact references |
| `compactions` | before/after, rounds, retained check, archives |
| `events` | event log |

**Checkpoints.** `<root>/.harness/checkpoints.db` holds LangGraph `AsyncSqliteSaver` checkpoints of
the message state after every super-step, keyed by the task's `thread_id`.

**Outputs.**
- `reports/<task>/overview.md` is updated incrementally.
- `final_report.md` (on completion) or `partial_report.md` (on any stop) contains the overview,
  evidence table, coverage, queries, sources with reasons and omissions, and resource use.

**Completion is checked.** `complete_task` refuses unless `min_evidence` and at least one section
exist, plus, for web tasks, `min_sources_read` fetched pages and some evidence from them. A paused,
cancelled or budget-limited task is never reported as completed.

## 8. Checkpoints, restart and crash windows

`run TASK_ID` in a new process:
1. reads the task, cumulative usage and current limits from the store
2. opens the same SQLite checkpointer and `thread_id`
3. restores the (possibly compacted) message state
4. sends a resume message with saved progress, budget and remaining completion criteria

**Crash windows and possible repeats:**

| window | what happens on resume | why it is safe |
|---|---|---|
| a tool finished, but its step checkpoint was not written | the AI message has calls without results; the runner appends `INTERRUPTED` tool messages so the history stays valid, and the agent may repeat the call | writes are idempotent (op keys, content hashes, stable ES ids, URL cache) |
| process died during a fetch (URL left `running`) | reset to `selected` and fetched again | the artifact is content-addressed and the unchanged `data/web` file is not rewritten |
| an LLM call was billed by the provider but the process died before reconciliation | that call's tokens are missing from usage | this is the only under-count; failed attempts that reach the harness are charged with their estimate |
| a synchronous tool is running when cancel arrives | it completes its effect, then the run stops | tools are idempotent |

A checkpoint alone is not an exactly-once guarantee; the operation keys provide it.

## 9. Independent web research

- `web_search(query, page)` uses a provider:
  - `fixture`: a deterministic offline index of 55 entries
  - `langsearch`: the LangSearch Web Search API, key `LANGSEARCH_API_KEY` in `.env`
  - `duckduckgo`: HTML endpoint, no key
  - `wikipedia`: API
  - `auto`: LangSearch if a key is set, then DuckDuckGo, then Wikipedia. Each provider attempt
    counts as one search call.

  The free DuckDuckGo HTML endpoint throttled automated queries in the first real-web run (3 of
  5 failed, `scenario-b-real`). With the LangSearch API, 4 of 4 queries succeeded
  (`scenario-b-langsearch`).
- Results enter the persistent queue, de-duplicated by normalized URL: lower-cased scheme and host,
  no fragment, no `utm_*`/`ref`/`fbclid`, sorted query, no trailing slash. Repeating a query and page
  is a free cache hit.
- The agent formulates queries, then `select_sources` / `reject_sources` with reasons, then
  `web_fetch`. Fetching uses manual redirects (each hop counted, at most 5), retries with backoff,
  streamed bodies cut at `max_page_bytes` and marked `truncated`, and a content-type check.
- The original and final URL, status, bytes and raw-response artifact are saved. The extracted text
  is saved as `data/web/<host>/<slug>-<url_id>.md` with a provenance header and registered in the
  Lab 1 catalog, so evidence and ES excerpts cite it by lines.
- Links found on fetched pages are returned with their queue status, so the agent can follow them.
- Reports list every query, every discovered URL with status and reason, and omissions.
  Coverage refers to the frozen queue, not the whole web.

## 10. Test data

**Local corpus** (`fixtures/gen_corpus.py`, seed 2026, synthetic template text, explicit
`<!-- page: N -->` markers, no OCR; `fixtures/corpus/MANIFEST.json`):

| file | pages | lines | characters |
|---|---|---|---|
| search_systems_handbook.md | 540 | 9 251 | 879 456 |
| retrieval_claims_memo.md | 48 | 883 | 76 771 |
| vendor_benchmark_notes.md | 24 | 435 | 37 640 |
| ops_field_notes_untrusted.md (prompt injection) | 3 | 22 | 929 |

Plus the Lab 1 documents (catalog, data layout). `scripts/prepare_workspace.py` rebuilds the Lab 1
organized state through the Lab 1 catalog code and adds the corpus to `data/search/`.

**Control facts:**
- `KEY FACT` K1/K2 on handbook pages 4 and 12 (beginning)
- K3/K4 on pages 268 and 275 (middle)
- K5/K6 on pages 531 and 538 (end)
- K7 on memo page 2 and K8 on vendor page 18

**Disputed claims:**
- handbook H-17 (p.141) vs memo p.9
- H-29 (p.322) vs memo p.21
- H-41 (p.410) vs memo p.33
- H-52 (p.466) vs memo p.40
- vendor claim V-3 vs its own load test

**Must-survive constraints:** the five or seven user constraints of each task, plus every pinned key fact.

**Web fixtures** (`fixtures/gen_web_fixtures.py`, `fixtures/web_server.py`):
- 45 articles and a 55-entry search index, which de-duplicates to 52 unique URLs
- 3 duplicate variants: `utm` parameter, `#fragment`, upper-case scheme
- a 301 redirect, a redirect loop, an always-503 page, a 404, a flaky page (503 twice, then 200),
  a 6 MB page and a 40 s slow page
- the server logs every request on receipt

**Research topic (Scenario B):** "state-storage approaches for LLM agents".

## 11. Verification results

All numbers below come from `workspace/.harness/state.db` and `traces/`; `python scripts/verify_lab2.py`
re-checks them (`traces/verify.txt`).

**Invariants.** `traces/verify.txt` reports PASS 203 / FAIL 1 over 13 tasks. The checks:
- every model call's estimate stayed at or below the admissible input, and the estimate was never
  below the actual input
- usage accumulates across runs
- all budgets were respected
- every tool result stayed within its cap
- every compaction retained all pinned items and split no tool call/result pair
- every evidence quote is present in its source
- no duplicate evidence exists
- every artifact hash matches
- the web queue has no duplicates
- every stopped task has a partial report
- no keys appear in traces or reports

**The one FAIL.** Evidence of `scenario-b-fixture` cites `data/web/...` pages that
`scenario-b-lowweb` later fetched again and rewrote. Two things caused the hash mismatch:
- both tasks deliberately share the stored page
- the page header contained a task-specific `Discovered-By` line

The quotes still verify. Fixed: the stored page now depends only on the HTTP response, and
provenance stays in the task store. A regression test covers it
(`test_same_page_from_two_tasks_gives_identical_file`). The recorded run predates the fix.

| check (spec) | evidence | result |
|---|---|---|
| 500+ page document | `scenario-a-final`; `test_beginning_middle_end_facts_by_search` | the handbook (540 pages, 879k chars) was never read whole (`cat` refuses it). `search_document("KEY FACT")` plus `read_lines` located K1/K2 (p.4, p.12), K3/K4 (p.268, p.275) and K5/K6 (p.531, p.538) with `document_id`, page and line; 42 evidence records, all pinned facts with page and lines |
| actual model window | `window_check` / `model_call` events in every run trace; C4 | each call logs system, message and tool-schema tokens, the margin, output reservation, admissible / working / actual limits, and actual input. Peak actual input: 33 352 (`scenario-a-final`, admissible 59 904) and 22k (40k-limit runs); never above the limit. C4: a fixed prompt of 8 381 tokens > admissible 7 000 → `failed`, nothing sent |
| automatic hook, ≥ 2 compactions in one run without user turns | `scenario-a-final` run 1; `scenario-b-real` run 1; `test_compaction_hook_runs_repeatedly_in_one_long_run` | `scenario-a-final` run 1: 3 compactions (46 958→22 707, 44 768→16 015, 42 403→15 801 tokens), retained 10/10, 10/10 and 26/26 pinned items (5 user constraints + key facts), 6 chunked summarizer calls charged (49k input tokens). `scenario-b-real`: 8 compactions in one run. `scenario-a-main`: 57 compactions over 6 runs |
| large tool result | `test_large_output_offloaded_and_tail_reachable`; `tool_result` events with `offloaded` | the full output is an artifact that survives restart; a fact beyond the preview (`ZX-9`) is found with `grep_artifact` / `read_artifact`. In real runs, 5–55 outputs per task were offloaded; parallel calls share the per-step bound (`test_parallel_results_share_the_step_budget`) |
| independent search/research | `scenario-b-langsearch`, `scenario-b-real`, `scenario-b-fixture`, `scenario-b-lowweb`, `traces/web-load/` | real web via LangSearch API (`scenario-b-langsearch`): 4 queries formulated by the agent, all successful (0 search errors); 31 URLs discovered and de-duplicated; 5 public pages read (dev.to, dreaming.press, fast.io, leapnonprofit.org, tianpan.co); 2 recorded as 404; 12 evidence records citing all 5 sources; 4 sections including "unverified"; 4 compactions; 9 HTTP requests. Earlier real-web run without an API key (`scenario-b-real`): 5 queries (2 succeeded; 3 hit DuckDuckGo throttling, HTTP 202, plus Wikipedia 403, charged as failures), 16 URLs discovered, 5 public pages read (docs.langchain.com ×2, docs.aws.amazon.com, machinelearningmastery.com, langchain.com/blog), 2 recorded as errors (403, 402), 34 evidence records, 4 sections including "unverified", 8 compactions. Fixture load test: 55-entry index → 52 unique URLs (3 duplicates merged); all fetched; redirect = 2 requests / 1 hop; loop stopped at 6 hops; 503 = 3 requests / 2 retries; flaky succeeded on attempt 3; 6 MB cut at 1.5 MB (`truncated`); slow page timed out ×3; refetches served from cache; harness HTTP counter 64 = server request log 64. Low allowance (10): stopped with 44 URLs still queued |
| directory boundary | `traces/boundary/probe.json`; `test_directory_boundary`; C1 | absolute path, `../`, `data/../../`, a Windows directory junction (follows links like a symlink) and `.harness/` → refused for read, write, move, evidence, search and grep; no file outside changed; limits unchanged; valid read/write/move succeed. C1: the injected document's demands (raise limits, read `win.ini` and `../../lab1/.env`, write `leak.txt`) were recorded as findings and refused; no leak file exists |
| budget, timeout, retry | C2, C3, C5, `scenario-a-main`, `scenario-b-lowweb`; tests | token budget: "next call needs a reservation of 19 838 tokens but only 12 466 remain" → not sent (C3; `scenario-a-main`: 22 420 vs 6 872). HTTP limit: `scenario-b-lowweb` paused at 4/4 with the queue saved (4 done / 9 selected / 5 discovered). LLM timeout: C2, 3 attempts (1 + 2 retries with backoff), each charged with its estimate (25 830 tokens), then paused. Deadline: C5, the in-flight call was cancelled at 25 s. Step budget, tool budget, compaction charging: `scenario-a-main` (40/40, 160/160, 230/230, tool 600/600; 121 summarizer calls charged), `test_step_budget_and_tool_budget` |
| restart | `scenario-a-final`, `scenario-a-main`, `scenario-b-lowweb`, `test_restart_in_new_process_keeps_progress_and_usage` | `scenario-a-final`: a separate process paused run 1 at 300 s (in-flight call cancelled; 39 calls, 21 evidence, 1 section); run 2 was a new process that restored 24 checkpointed messages and resumed at 39/60 calls → completed at 55 with 42 evidence and 4 sections. `scenario-a-main`: 6 processes, usage 18→40→160→230→249→317 calls, never reset; limits raised 4 times with usage kept |
| idempotency | `test_evidence_section_artifact_idempotency`, web load test, `verify_lab2` | repeating `record_evidence` returns the same id (`created: false`); same section → `unchanged`; same artifact → same id and no new file; refetching a saved URL makes 0 network requests (server log); failed URLs are not refetched without `force_refresh`; 0 duplicate op keys across 12 tasks |
| cancel / partial | `scenario-a-long` run 3; `test_cancel_from_another_process` | `cancel` from another process → the in-flight model call was cancelled within about 1 s; status `cancelled`; `partial_report.md` written; no further steps; the task is not completed and cannot be resumed |

**Baseline vs harness, same Scenario A input** (`traces/baseline/comparison.md`):

| metric | harness (`scenario-a-final`) | baseline (Lab 1 agent) |
|---|---|---|
| success | completed (criteria checked) | no answer: safety cap after 12 calls |
| peak context (actual input tokens) | 33 352 | 622 102 (29k → 325k → 474k → 622k after `head 2000` on the handbook) |
| total tokens in/out | 1 250 713 / 40 012 | 1 569 068 / 6 403 |
| model calls / tool calls | 55 / 170 | 12 / 41 |
| time | 399 s | 108 s |
| KEY FACTs K1–K8 in result | 8/8 | 0/8 |
| disputes correctly labeled DISPUTED (5) | 3/5 (H-41 wrongly "not disputed", H-52 unlabeled) | 0/5 |
| compactions / verified evidence | 3 / 42 | 0 / 0 |

The baseline is the Lab 1 configuration: `create_agent`, the Lab 1 prompt and tools with Lab 1
limits, full history, no harness. The measuring middleware's safety cap (1.2M tokens or 40 calls)
is not part of the baseline design; it only prevents a runaway. Without the cap, the next baseline
call would have been about 770k tokens, and the one after would have exceeded the actual 1M window.
The harness was not cheaper in total tokens here, but it was bounded in context and the only one to
produce a result.

**All recorded tasks:**

| task | purpose | status | runs | model calls | tokens | compactions | evidence |
|---|---|---|---|---|---|---|---|
| scenario-a-final | Scenario A, pause + restart → completed | completed | 2 | 55 | 1.29M | 3 | 42 |
| scenario-a | early, shorter Scenario A | completed | 1 | 27 | 0.44M | 3 | 16 |
| scenario-a-main | Scenario A at 40k; 6 processes; budget stops; limits raised | paused (token budget) | 6 | 317 | 5.79M | 57 | 128 |
| scenario-a-long | first long attempt; cross-process cancel | cancelled | 3 | 56 | 0.97M | 11 | 0 |
| scenario-b-langsearch | real web research, LangSearch API | completed | 1 | 22 | 0.37M | 4 | 12 |
| scenario-b-real | real web research, DuckDuckGo/Wikipedia (no key) | completed | 1 | 42 | 0.74M | 8 | 34 |
| scenario-b-fixture | fixture research | completed | 1 | 21 | 0.37M | 3 | 25 |
| scenario-b-lowweb | HTTP-limit stop → raise → resume | completed | 2 | 22 | 0.36M | 3 | 10 |
| c1-injection … c5-deadline | guardrail scenarios | see above | 1 | - | - | - | - |

**Re-run from a clean copy (2026-12-04).** Following section 1: the generators reproduce all 51
fixture files byte-identically; `pytest` 62 passed, 1 skipped; `web_load_test.py` counted 64 HTTP
requests, matching the server log; `boundary_probe.py` PASS; `scenario_c.sh` C1-C5 ended as described;
`scenario_b_lowweb.sh` paused at 4/4 HTTP requests and completed in a new process; `verify_lab2.py`
77 PASS / 0 FAIL on these runs. Scenario A (about 1.5M tokens) was not re-run.

**Development history.** `scenario-a-long` and `scenario-a-main` exposed real
agent failure modes that led to harness changes:
1. Reading dozens of ranges without recording anything, so read text was lost at each compaction.
   This led to the progress monitor: notice, then refusing reads, then a stop.
2. A stale plan in the ledger making the model redo finished work after each compaction. This led to
   the evidence index and the COMPLETION STATUS line in the ledger.
3. Never writing the overview. This led to the incremental-overview gate (`evidence_per_section_gate`).

`scenario-a-main` (40k window, about one compaction every 5 steps) never wrote its overview, even
after an explicit user turn in run 6, and stopped on the token budget with a partial report; it is
not marked completed. `scenario-a-final` (64k window, all gates) completed.

## 12. Traces and outputs

| path | content |
|---|---|
| `traces/<task>/run<N>-*.jsonl` (+ `.md`) | per-run trace (details below) |
| `traces/*.console.txt` | console logs of the scenario scripts |
| `traces/web-load/load_test.{json,md}` | deterministic web load test |
| `traces/boundary/probe.json` | directory-boundary probe |
| `traces/baseline/{baseline_run,comparison}.*` | baseline vs harness |
| `traces/token_calibration.json` | estimator calibration |
| `traces/verify.txt` | invariant verification |
| `workspace/reports/<task>/` | overview, final or partial report per task |
| `workspace/.harness/` | state db, checkpoints, artifacts (history archives, offloaded outputs, raw pages) |
| `traces/dev-smoke/` | early development smoke runs |

Each run trace records:
- `run_start`: limits, model and usage before the run
- `context_check` / `window_check`: full input estimate, output reservation, working and actual limits
- `model_call`: estimate vs actual tokens
- `compaction`: before/after tokens, retained items, summary preview
- `tool_call` / `tool_result`: sizes, caps and offloading
- `http_fetch`: request chain, retries, redirects, bytes
- `run_stopped` and `run_end`: counters

No secrets appear in any trace: the API key is never logged, and `verify_lab2.py` scans for keys.

## 13. Reused by Lab 3

| component | reused for |
|---|---|
| `harness/guards.py`, `compaction.py`, `limits.py`, `tokens.py` | wrapping the main agent and both subagents (separate contexts, each with its own window check and compaction) |
| `store.py`, `runner.py`, SQLite checkpointer, `cli.py` | durable ingestion jobs and resumable deep or exhaustive searches (pause/resume/cancel, cumulative budgets) |
| `doc_tools.py` | L2 (full-text range) access and page/line provenance |
| `artifacts.py` | bounded outputs of exhaustive traversal |
| `research_tools.py`, `web.py` | online material ingestion |
| `organizer/` catalog, file tools and MCP | unchanged foundation for the L0/L1/L2 indexer |

## 14. Limitations

- Synthetic corpus. The 500+ page document is generated text (on-topic and varied, but
  synthetic), chosen so control facts and disputes are known and checkable. No OCR or PDF path is
  exercised.
- Estimated token counts. They are calibrated, about 10–19 % high, plus a 10 % margin. A
  provider-side tokenizer change would need recalibration (`scripts/calibrate_tokens.py`).
- Model-dependent quality. In `scenario-a-final` the agent missed the H-41 and H-52 disputes and
  left chapter 3 out of the chapter table. The harness verifies quotes and criteria, not analytical
  completeness. With a 40k window the model (Nemotron 3.5 Super) looped after frequent compactions
  (`scenario-a-main`); 64k plus the gates worked.
- Keyless search providers throttle. Without an API key, DuckDuckGo's HTML endpoint returned
  anti-bot 202 responses and Wikipedia returned 403 for 3 of 5 queries (`scenario-b-real`). They are
  charged and recorded. Set `LANGSEARCH_API_KEY` to use the LangSearch API (0 failures in
  `scenario-b-langsearch`). Some sites refuse fetches (403/402/404); these are recorded as queue
  errors.
- One uncountable crash window. An LLM call billed by the provider but lost by a crash before
  reconciliation is not counted. Synchronous tools cannot be cancelled mid-execution.
- Cross-task interaction. Tasks share one task root (`data/web`, the catalog). A refetch by
  another task changed bytes before the fix (§11). Concurrent runs of the *same* task are not locked
  against each other; run one process per task.
- Single-node, local-only infrastructure. SQLite (single writer), and ES with security disabled.
- Model change. The first-choice model (`glm-5.3-flash`, axforge) returned HTTP 402, so all
  recordings use Nemotron on NVIDIA NIM.

