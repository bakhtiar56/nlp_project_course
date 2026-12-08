# Lab 1: Conversational file organizer (LangGraph ReAct, tools, MCP, skills)

A conversational CLI agent that inspects small text documents in `workspace/input/`, organizes
them into topic folders under `workspace/data/`, keeps a document catalog
(`workspace/catalog.json`), and stores selected excerpts with metadata in Elasticsearch
**through a separate MCP server**. Its output (data layout + catalog + excerpt index) is the
input contract for Lab 3.

```
lab1/
├── organizer/            agent package
│   ├── agent.py          prebuilt create_agent + MCP client wiring
│   ├── cli.py            interactive CLI, history management, tracing, /commands
│   ├── tools.py          the 8 required tools + catalog/skill helper tools
│   ├── workspace.py      path normalization + containment (../, absolute, symlink escapes)
│   ├── catalog.py        catalog.json (stable UUIDs, hashes, indexing/sync status)
│   ├── skills.py         SKILL.md loader (metadata in prompt, body on demand)
│   ├── prompt.py         system prompt
│   ├── trace.py          JSONL + Markdown traces
│   └── config.py         environment configuration
├── mcp_es/server.py      Elasticsearch MCP server (FastMCP, stdio)
├── skills/organize_files/SKILL.md
├── skills/index_excerpts/SKILL.md
├── fixtures/initial_input/   14 source files (copied to workspace/input by the reset script)
├── fixtures/new_arrivals/    2 files added by the user during the session
├── workspace/            input/, data/, catalog.json (resulting state of the demo)
├── demo/*.txt            scripted conversations used to record the traces
├── traces/               recorded sessions (.md readable, .jsonl machine-readable, console log)
├── exports/              exported ES records, mapping, catalog, data layout
├── scripts/              run_demo.sh, reset_workspace.py, export_index.py, verify_lab.py
├── tests/                tool contracts + MCP/Elasticsearch integration tests
├── docker-compose.yml    Elasticsearch 8.19.3 single node
└── requirements.in/.txt  dependencies (requirements.txt fully pinned)
```

## 1. Installation

Requirements: Python 3.11, Docker (for Elasticsearch), an OpenAI-compatible tool-calling LLM
endpoint. The recorded traces use `nvidia/nemotron-3.5-super-vl-120b-a12b` on NVIDIA NIM
(`https://integrate.api.nvidia.com/v1`). `glm-5.3-flash` (axforge) was the first choice, but the
account returned HTTP 402 (quota) and it could not be used for the recordings.

```bash
cd lab1
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt   # fully pinned (uv pip compile); key pins below
cp .env.example .env              # then put your key in LLM_API_KEY - .env is gitignored
```

Key pinned versions: `langchain==1.4.10`, `langgraph==1.2.20`, `langgraph-prebuilt==1.1.1`,
`langchain-openai==1.7.4`, `langchain-mcp-adapters==0.3.2`, `mcp==1.30.0`,
`elasticsearch==8.19.3` (client) with server image `elasticsearch:8.19.3`.

Environment variables (`.env.example`): `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL`,
`LLM_ENABLE_THINKING` (sends `chat_template_kwargs.enable_thinking`), `LLM_MAX_TOKENS`,
`LLM_TIMEOUT_S`, `ES_URL`, `ES_INDEX` (default `lab1-excerpts`, the dedicated teaching index),
optional `WORKSPACE_DIR`, `AGENT_RECURSION_LIMIT` (default 60). Secrets live only in `.env`.

## 2. Workspace and index preparation

```bash
docker compose up -d                          # Elasticsearch 8.19.3 on :9200 (security off, local only)
curl http://localhost:9200/_cluster/health      # repeat until it answers (first start takes 1-2 min)
# port 9200 is used by every lab's compose file: run `docker compose down` in the other lab first
python scripts/reset_workspace.py             # fixtures -> workspace/input, empty data/, delete catalog + teaching index
```

The index is created by the MCP server on first write with an explicit strict mapping
(see `mcp_es/server.py` / `exports/es_mapping.json`).

## 3. Running

```bash
python -m organizer.cli                                   # interactive
python -m organizer.cli --script demo/demo_main.txt --session-name 01-main   # one recorded session
bash scripts/run_demo.sh      # reset + all 4 sessions (main, ES down, retry, MCP missing) + verify + export
```

`run_demo.sh` simulates failures without touching the real setup: session 2 runs with
`ES_URL=http://127.0.0.1:9` (closed port), session 4 with `MCP_ES_COMMAND=no-such-mcp-server-binary`.

CLI commands: `/exit` or `/quit` (closes the CLI), `/history` (message counts + invariant check),
`/graph` (Mermaid of the compiled graph), `/limit N` (execution limit), `/catalog`, `/help`.
In script files, `!copy src dst` performs a *user* action outside the agent (used to drop the
two new files into `workspace/input` mid-session) and `!note` annotates the trace.

Every session writes `traces/<name>-<timestamp>.md` (readable) and `.jsonl` (events:
`session_start`, `turn_start` with `run_id`, `node` transitions, `tool_call`, `tool_result`,
`ai_message`, `error`, `turn_end` with the transition list, `user_action`, `session_end`).

Checks and exports:

```bash
pytest -q                                      # tool contracts + MCP integration (ES tests skip if ES is down)
python scripts/verify_lab.py --expect-new-arrivals   # file preservation, catalog <-> disk <-> Elasticsearch
python scripts/export_index.py                 # exports/es_excerpts.jsonl, catalog.json, data_layout.txt, es_mapping.json
```

## 4. Agent and the prebuilt graph

The agent is `langchain.agents.create_agent` (the current LangGraph-based prebuilt factory that
replaces the deprecated `langgraph.prebuilt.create_react_agent`). No nodes, edges, reducers or
loop are written by hand. It receives the LLM (`ChatOpenAI` pointed at the NVIDIA NIM endpoint, model `nvidia/nemotron-3.5-super-vl-120b-a12b`,
`temperature=0`, `timeout=120s`, `max_retries=2`), all tools (8 file tools, 6 catalog helpers,
`load_skill`, and the 5 MCP tools discovered at runtime) and the system prompt. Two middlewares
wrap tool execution only (they add no graph nodes): `ToolExceptionToObservation` turns an exception
escaping a tool (e.g. a dead MCP transport) into an error `ToolMessage` with the right
`tool_call_id`; `SkillGate` returns `SKILL_NOT_LOADED` for `move` until `organize_files` is loaded and
for `upsert_excerpts`/`update_document_path` until `index_excerpts` is loaded.

Parallel tool calls: `ToolNode` executes the tool calls of one `AIMessage` concurrently (one
`Send` per call - which is why traces show `tools(xN)`). All file/catalog tool bodies run under one
lock so moves and catalog read-modify-write cycles never interleave.

Compiled graph (`/graph` output, also in each trace header):

```mermaid
graph TD;
  __start__([__start__]) --> model;
  model -.-> tools;
  model -.-> __end__([__end__]);
  tools -.-> model;
```

* State: `AgentState` with `messages` reduced by `add_messages` (append, or replace by id).
* model node: calls the LLM with `system_prompt + state.messages` and the bound tool schemas;
  appends one `AIMessage` (possibly with `tool_calls`).
* conditional routing after `model`: if the last `AIMessage` has `tool_calls` → `tools`,
  otherwise → `__end__`. This is the ReAct "reason → act" switch.
* tools node (`ToolNode`): executes every tool call of that message (in parallel), appends one
  `ToolMessage` per call with the matching `tool_call_id` (errors become observations).
* return to model: edge `tools → model`, so the model observes results and decides again.
* message accumulation: every node only returns *new* messages; the reducer appends them, so
  the state grows `Human, AI(tool_calls), Tool, Tool, AI(tool_calls), Tool, ..., AI(final)`.
* termination: normally when the model answers without tool calls (`model → __end__`). The
  graph also has an execution limit: `recursion_limit` (super-steps per run,
  default 60, `/limit N`). Exceeding it raises `GraphRecursionError`; the CLI stops the turn,
  drops a trailing unanswered tool-call message, records the error and keeps the session alive.

Trace excerpt (turn transitions as recorded in `traces/01-main-*.md`):

```
turn 6  (re-index):     __start__ -> model -> tools(x2) -> model -> __end__
turn 7  (move + sync):  __start__ -> model -> tools -> model -> tools -> model -> tools -> model -> __end__
turn 12 (/limit 4):     __start__ -> model -> tools -> model -> tools(x6) -> __interrupted__
```

## 5. Conversation history

The CLI owns `history: list[BaseMessage]` (no checkpointer, to keep it explicit):

1. Each user input becomes a `HumanMessage` (system instructions are never in history: they are
   passed separately via `create_agent(system_prompt=...)`).
2. The graph is invoked with `history + [human]` and streamed with `stream_mode="updates"`; each
   update contains only the messages a node produced.
3. After the turn, `history.extend([human] + new_messages)` - each message is appended exactly
   once, never the whole returned state (which would duplicate history).
4. `check_history` verifies after every turn that each tool call has exactly one `ToolMessage`
   with its `tool_call_id`, no orphans, no duplicate ids; the result is logged per turn.
5. Because the full history is resent, contextual requests like "move this file",
   "what remains?" or "put it in Elastic" are resolved from earlier turns.

## 6. Tools

All tools return JSON `{"ok": true, "tool": ..., ...}` or `{"ok": false, "tool": ..., "error":
{"code", "message", ...}}`. Paths are workspace-relative; `Workspace.resolve` normalizes `\`,
accepts an optional `workspace/` prefix, resolves symlinks and rejects anything outside the
workspace (`OUTSIDE_WORKSPACE`). Output is bounded.

| Tool | Arguments | Behavior |
|---|---|---|
| `cat` | path | text, line_count, size, `truncated` (20 000 chars); NOT_FOUND / IS_A_DIRECTORY / NOT_UTF8 |
| `head` | path, n | first n lines with 1-based numbers; INVALID_N for n<1 / non-integer; max 2000 |
| `tail` | path, n | last n lines in original order with numbers; empty file → `[]` |
| `grep` | pattern, path, recursive, max_matches, regex, ignore_case | literal (or regex) search; `{path, line, text}`; `total_matches`, `remaining`, `truncated` |
| `ls` | path | one level, folders first then name (stable), name/type/size/path; always reads disk |
| `write` | path, content, mode | `create` (fails on existing), `overwrite`, `append`; creates parents; refuses catalog.json |
| `move` | source, destination | input→data or data→data only; creates parents; never overwrites (CONFLICT + `suggested_destination`); verifies hash; updates catalog; sets `es_sync=pending` for indexed docs |
| `web_fetch` | url | http(s) only, 10 s timeout, 200 KB limit, redirects; url/final_url/status/text/truncated; HTTP_ERROR / TIMEOUT / NETWORK_ERROR |

Helpers: `catalog_list` (filters folder / indexing_status / es_sync; always returns
`needs_attention` = pending syncs and indexing errors), `catalog_get`, `catalog_update` (title/category/notes),
`catalog_record_indexing`, `catalog_mark_synced`, `document_info` (id, path, current hash and
line count for indexing), `load_skill`.

## 7. Elasticsearch through MCP

`mcp_es/server.py` is a thin FastMCP server started by the agent over stdio as a separate
process (`python -m mcp_es.server`); the agent discovers its tools with
`langchain_mcp_adapters.load_mcp_tools` on a persistent session. Tools:

* `upsert_excerpts(document_id, current_path, title, category, content_hash, excerpts[{start_line,
  end_line, text?, summary?, tags?}])` - verifies the file exists, that `content_hash` equals the
  current bytes, that ranges are valid, non-blank and at most 15 lines, and (if given) that `text` matches; the stored
  `text` is always the exact source lines. Bulk `index` with `_id = excerpt_id` →
  repeat = `updated`, not a new record.
* `search_excerpts(query, size, category?, document_id?)` - BM25 `multi_match` over text^2,
  title^1.5, summary, tags, path; returns text, path, lines, document_id, score, highlight.
* `update_document_path(document_id, new_path)` - `update_by_query` after a move; category is
  derived from `data/<category>/`, the same rule as the catalog.
* `count_excerpts(document_id?)`, `index_status()`.

Elasticsearch failures return `ES_UNAVAILABLE` / `ES_TIMEOUT` / `ES_ERROR`; the agent then records
`indexing_status=error` (never "indexed"), and after a move with failed sync the catalog keeps
`es_sync=pending` until a later retry succeeds. If the MCP server itself cannot start, the CLI
still starts and the system prompt tells the model that indexing is unavailable.

## 8. Skills (selective loading)

`skills/organize_files/SKILL.md` and `skills/index_excerpts/SKILL.md` follow the Agent Skills
format (YAML frontmatter `name`, `description` + procedure). Only the name and description are in
the system prompt; the body is returned by the `load_skill` tool when the model starts the
matching task. The traces show `load_skill(organize_files)` on the organization turn and
`load_skill(index_excerpts)` only when indexing is first requested.

## 9. Data contract for Lab 3

### Catalog document (`workspace/catalog.json` → `documents[]`)

| field | meaning |
|---|---|
| `document_id` | UUID4 assigned on first move; never derived from the path; survives moves |
| `original_path` | path in `input/` when first organized |
| `current_path` | workspace-relative current path (`data/<category>/<file>`) |
| `title` | first heading/line, editable via `catalog_update` |
| `category` | top-level data folder |
| `content_hash` | `sha256:<hex>` of the bytes (not name/path); unchanged by moves |
| `indexing_status` | `not_indexed` \| `indexed` \| `error` \| `skipped_empty` |
| `es_sync` | `ok` \| `pending` (move done, ES path update not yet confirmed) |
| `excerpt_count`, `last_indexed_at`, `indexed_hash`, `last_error` | indexing provenance |
| `size_bytes`, `line_count`, `notes`, `path_history`, `created_at`, `updated_at` | navigation & audit |

### Elasticsearch excerpt (index `lab1-excerpts`)

| field | type | meaning |
|---|---|---|
| `excerpt_id` | keyword | `sha256(document_id|content_hash|start-end)[:32]`, also the ES `_id` |
| `document_id` | keyword | → `catalog.document_id` |
| `current_path` | keyword (+text) | same as catalog; updated after moves |
| `title`, `category` | text+keyword / keyword | copied from the catalog |
| `text` | text (english) | exact source lines `start_line..end_line` |
| `start_line`, `end_line` | integer | 1-based, inclusive |
| `content_hash` | keyword | hash of the file version the excerpt was cut from |
| `indexed_at` | date | last write |
| `summary`, `tags` | text / keyword | optional model-written metadata (does not replace `text`) |

Relation: `excerpt.document_id → catalog.document_id`; `current_path` gives the folder and the
line range allows reading adjacent lines. Empty files are kept in the catalog (`skipped_empty`,
with a note) and never indexed.

Reproducible indexing: the exported records are in `exports/es_excerpts.jsonl`; the full state is
reproduced by `reset_workspace.py` + `python -m organizer.cli --script demo/demo_main.txt`.

## 10. Test data

`fixtures/initial_input/` (14 UTF-8 files, all < 1 KiB, 4 topics: courses, projects, meetings,
instructions):

* course notes: `lecture03_inverted_index.md`, `ir_ranking_bm25_notes.txt`,
  `transformers_attention.md`, `team_beta/notes.md`
* projects: `proj_semantic_search_proposal.md`, `chatbot_project_spec.txt`, `search_note.md`
* meetings: `meeting_2026-10-02_kickoff.md`, `sprint_review_2026-10-16.txt`, `team_alpha/notes.md`
* instructions: `setup_python_env.md`, `elasticsearch_docker_guide.md`
* edge cases: `empty_placeholder.md` (0 bytes), `ideas_and_todo.txt` (ambiguous: course + project +
  personal todo), `team_alpha/notes.md` and `team_beta/notes.md` (same name, different folders and
  topics → name conflict when both land in one folder)

`fixtures/new_arrivals/` (copied in mid-session): `lecture07_query_processing.md`,
`meeting_2026-11-13_retro.md`.

## 11. Verification scenarios → evidence

Recorded with `bash scripts/run_demo.sh` (model `nvidia/nemotron-3.5-super-vl-120b-a12b`, thinking on).
Traces: `traces/01-main-*.md|.jsonl` (12 turns, one process), `02-es-down-*`, `03-retry-*`,
`04-no-mcp-*`, console logs `*.console.txt`, checker output `01-main.verify.txt` (241 PASS / 0 FAIL)
and `99-final.verify.txt` (263 PASS / 0 FAIL). The history check found no problems in any turn.

| Scenario | Evidence | Result |
|---|---|---|
| Initial organization | 01-main turn 1: `ls`, `cat` ×14, `load_skill(organize_files)`, 14 `move`s | 14 files → 5 topic folders (courses, projects, meetings, instructions, unsorted); same-name `notes.md` files renamed `team_alpha_notes.md`/`team_beta_notes.md`; empty file → `unsorted` as `skipped_empty`; ambiguous `ideas_and_todo.txt` → `unsorted` with explanation. verify: identical bytes, nothing duplicated or lost |
| Conversation and browsing | 01-main turns 2-3 | lists `data/projects`, follows "what remains in input?" from context |
| Requested move | 01-main turn 2 (`data/courses/search_note.md → data/projects/`), turn 7 (`→ data/search/`) | old path gone, same `document_id` and `content_hash` in catalog |
| New input files | 01-main turn 9 after two `!copy` user actions | `ls` sees 2 new files; `catalog_list` used to confirm the rest are organized; only the 2 new ones moved |
| MCP indexing and search | turn 4 (`load_skill(index_excerpts)`, `document_info`, `upsert_excerpts` ×3, `search_excerpts`), turn 5 (search → `cat` source), turn 10 | 3 docs + new lecture indexed with 3-12-line excerpts; hits carry path, lines, document_id |
| Repeat and move after indexing | turn 6: `created: 0, updated: 3`, `count_excerpts` still 3; turn 7: `move` → `es_sync: pending` → `update_document_path` → `catalog_mark_synced`; turn 8 search shows `data/search/...` | no duplicates; catalog and ES expose the new path and category |
| Skills | `load_skill(organize_files)` only in turn 1, `load_skill(index_excerpts)` only in turn 4 (each once per session) | selective loading |
| Conflicts and errors | 01-main turn 11: `../.env` → `OUTSIDE_WORKSPACE`, `head n=0` → `INVALID_N`, missing → `NOT_FOUND`; 02-es-down: `ES_UNAVAILABLE` → `indexing_status: error`, move of indexed doc → `es_sync: pending`; 03-retry: both repaired; 04-no-mcp: MCP server cannot start, CLI runs, agent refuses to claim indexing | no data loss; failures are reported as errors |
| Tool contracts | `pytest -q` → 41 passed, 1 skipped (symlink creation needs Windows Developer Mode) | cat/head/tail/grep/ls/write/move + web_fetch success/redirect/404/timeout on a local HTTP fixture, containment, parallel moves |
| Graph and termination | trace headers include the Mermaid graph; every turn logs `__start__ -> model -> tools(xN) -> model ... -> __end__`; turn 12 with `/limit 4` ends `-> __interrupted__` (GraphRecursionError) and the session continues; `/exit` closes the CLI | |

The move `CONFLICT` path did not occur live (the model renamed the two `notes.md` files proactively,
as the skill instructs); it is covered by `test_move_conflict_no_overwrite`.

Re-run from a clean copy on 2026-12-04 (no venv, workspace, traces or `.env`; set up as in sections 1-2):
`pytest -q` 41 passed, 1 skipped; `run_demo.sh` ran all 4 sessions; verify gave 241 PASS / 0 FAIL after the
main session and 263 / 0 at the end. Folder choices differ slightly between model runs.

Earlier runs: `traces/failed-402-axforge/` (first provider refused
requests: HTTP 402 quota), `traces/failed-race-condition/` (bug found by the demo: parallel tool
calls raced on `catalog.json`; fixed with a tool lock + regression test), `traces/superseded/`
(earlier complete runs before prompt/skill refinements).

## 12. Limitations

* Lexical BM25 search only (embeddings/hybrid/L0-L2 navigation are Lab 3).
* Old excerpt versions are not cleaned up if a file's content changes (not required).
* History is in memory only; it is not persisted across process restarts (not required).
* Classification quality depends on the LLM; the system prompt and skill force reading contents
  and explaining ambiguous choices, but decisions are not deterministic.
* The symlink-escape test is skipped on Windows without Developer Mode (symlink creation needs
  privileges); the containment logic (`Path.resolve` + `is_relative_to`) is the same for symlinks.
* Elasticsearch runs with security disabled for local teaching use only.
