# Lab 3 - Hybrid navigational search (L0/L1/L2, main agent, deep + exhaustive subagents)

Lab 3 extends the Lab 1 organizer (file tools, `move`, stable `document_id` catalog, skills,
Elasticsearch through MCP) and the Lab 2 harness (range reading, hook compaction, budgets and
guardrails, tool-output limits, checkpoints, pause/resume) into a navigational search system:

* an ingestion agent organizes a folder into topic folders and builds L0/L1/L2,
* a main agent answers questions in a conversational CLI and delegates in natural language to
* a deep-search subagent (decomposes, several search rounds, cites evidence) and
* an exhaustive-search subagent (fixed finite scope, reads every L2 fragment, no top-k).

No ready-made corpus organizer (OpenViking etc.) is used: corpus organization, fragmenting,
navigation and search tools are implemented here (`navsearch/`). Elasticsearch does full-text and
vector search; LangChain/LangGraph `create_agent` is the agent loop.

Results are in [section 12](#12-results-and-verification).

---

## Contents

1. [Quick start](#1-quick-start)
2. [What carries over from Labs 1-2](#2-what-carries-over-from-labs-1-2)
3. [Corpus and test data](#3-corpus-and-test-data)
4. [L0/L1/L2 organization and Elasticsearch schemas](#4-l0l1l2-organization-and-elasticsearch-schemas)
5. [Embeddings](#5-embeddings)
6. [Ingestion agent (CLI with a folder parameter)](#6-ingestion-agent)
7. [Search and navigation tools](#7-search-and-navigation-tools)
8. [Agents: prompts, skills and tool sets](#8-agents-prompts-skills-and-tool-sets)
9. [Delegation and execution mode (non-blocking)](#9-delegation-and-execution-mode)
10. [Harness: budgets, guardrails, checkpoints, pause/resume](#10-harness-budgets-guardrails-checkpoints)
11. [CLI reference](#11-cli-reference)
12. [Results and verification](#12-results-and-verification)
13. [Traces and outputs](#13-traces-and-outputs)
14. [Limitations](#14-limitations)

---

## 1. Quick start

```bash
cd lab3
uv venv .venv --python 3.11 && uv pip install --python .venv/Scripts/python.exe -r requirements.txt   # pinned
cp .env.example .env          # fill LLM_API_KEY (NVIDIA NIM key; also used for embeddings)
docker compose up -d          # Elasticsearch 8.19.3 on :9200 (the Lab 2 container works too)
curl http://localhost:9200/_cluster/health    # wait until it answers (first start: 1-2 min)
# port 9200 is used by every lab's compose file: run `docker compose down` in the other lab first
.venv/Scripts/python fixtures/gen_corpus.py          # (already generated; deterministic, seed 2026)

bash scripts/scenario_ingest.sh     # agentic ingestion + pause/resume + rerun + new-files folder
bash scripts/scenario_search.sh     # main agent, 6 search combinations, deep + exhaustive delegation
.venv/Scripts/python scripts/reindex_idempotency.py
.venv/Scripts/python scripts/verify_lab3.py          # -> traces/verify.txt
.venv/Scripts/python -m pytest tests -q              # offline tests (scripted models, hash embeddings)
```

The exact ingestion command for a new-files folder (separate CLI invocation of the Lab 1 agent):

```bash
python -m navsearch.cli ingest --folder new_files --task-id ingest-new-files
```

`--folder` is a folder inside the workspace (copy new files there first). Interactive use:
`python -m navsearch.cli chat` (commands `/tasks`, `/result ID`, `/status ID`, `/exit`).

Model: `nvidia/nemotron-3.5-super-vl-120b-a12b` (thinking on) through NVIDIA NIM; actual window
1,000,000 tokens, working limits 48k (main/deep/exhaustive) and 64k (ingestion) - see section 10.

## 2. What carries over from Labs 1-2

| From | Reused as is | Extended in Lab 3 |
|---|---|---|
| Lab 1 organizer | `organizer/` file tools (`ls`, `cat`, `head`, `grep`, `move`), catalog (`catalog.json`), skills (`organize_files`), SkillGate, MCP server `mcp_es/` | catalog `document_id` is now deterministic (`doc-` + 10 hex of the content hash at first cataloguing; stable across moves); `Workspace` accepts extra source folders (new-file batches); MCP server gained `index_levels` and `levels_status` |
| Lab 2 harness | `harness/`: `create_agent` + middleware (RunGuard, CompactionMiddleware, ModelGuard, ToolGuard, skill gate), token estimator, artifacts, AsyncSqliteSaver checkpoints, task store, runner, pause/cancel watcher, partial reports, Lab 2 range-reading tools (`doc_outline`, `read_pages`, `read_lines`) | agent profiles (`harness/profiles.py`: tools/prompt/criteria per task kind); parent/child tasks with budget roll-up; status `idle` for a conversational session; durable scope registry and traversal tables; progress monitor knows the Lab 3 tools; schema migrations for old databases |

The Lab 2 test suite (62 passed, 1 skipped) still passes when run against the Lab 3 `harness/` and
`organizer/` packages (checked by copying Lab 2 and replacing those two packages).

## 3. Corpus and test data

`fixtures/gen_corpus.py` (seed 2026) writes:

* `fixtures/corpus/input/` - 44 files: the 14 Lab 1 input files unchanged (incl. an empty file and
  two `notes.md` in sub-folders) + 30 generated course/technical documents in five subjects (storage
  engines, checkpointing/recovery, search/IR, distributed systems, ML/NLP), markdown with headings and
  plain `.txt` files without headings, and a 64-page operations manual with `<!-- page: N -->` markers.
* `fixtures/corpus/new_files/` - 4 later files (2 Lab 1 "new arrivals" + 2 generated) for the
  new-files CLI scenario.
* `fixtures/expectations.json` - control facts with expected sources:
  exact codes (`ERR-CKPT-4471`, `wal.fsync_interval_ms = 250`, `RFC-0042`, `ERR-CKPT-5120` in new_files),
  paraphrases (durability after power loss; leader failure), cross-document chains (Project Heron ->
  Tern snapshots -> partial step lost; Kestrel KV -> size-tiered compaction -> 2x disk), an unanswerable
  question (Kestrel KV license), and the finite exhaustive scope: 19 limitation mentions in the storage
  documents, 16 marked `Known limitation (LIM-xx)` (incl. manual pages 41, 57, 62) and 3 phrased without
  the marker (only found by reading the text).
* `fixtures/MANIFEST.json` - frozen demonstration manifest (`document_id`, path, original path, title,
  content hash, size) written by `python -m navsearch.cli manifest` after ingestion.

## 4. L0/L1/L2 organization and Elasticsearch schemas

```
workspace/
  input/            unsorted files (initial corpus)        new_files/   later batch (CLI --folder)
  data/<topic>/     organized documents (Lab 1 move)        catalog.json Lab 1 catalog (document_id)
  levels/l0.json                       L0
  levels/l1/<document_id>.json         L1
  levels/l2/<document_id>.jsonl        L2 (all text)
  .harness/state.db checkpoints.db embeddings.db artifacts/     (harness state; not reachable by file tools)
```

| Level | Contents | Ids / positions | Navigation |
|---|---|---|---|
| L0 corpus | every catalogued document in `data/`: folder, path, title, description, hash, L1 pointer, #sections, #fragments, pages; folder counts | `document_id` | `l0_list(folder, cursor)` - complete, paginated |
| L1 document | title, description, summary, keywords, sections `{section_id, title, start_line, end_line, page_start, page_end, summary, fragment_ids}` | `section_id = <document_id>#sNN` | `l1_open(document_id)` |
| L2 source text | all text of the document in fragments: exact lines copied from the file, `section_id`, `ordinal`, line and page range, `prev_id`/`next_id`, content hash | `fragment_id = <document_id>#fNNN` | `l2_read(fragment_id / section_id / document_id+lines, neighbors)`; back to `l1_open` |

**Who decides what.** The ingestion agent chooses the folder, title, description, summary, keywords
and the section boundaries from the content (merging tiny headings, splitting un-headed text,
chapter/page structure for the manual). Deterministic code (`navsearch/levels.py`) validates the
proposal - document organized and unchanged since cataloguing (hash), ranges inside the file,
ordered, non-overlapping, every non-blank line covered - and cuts each section into L2 fragments of
<= 24 lines / 2,400 characters at blank lines, page markers or headings. An unchanged file is never
rebuilt (`outcome: unchanged`), so repeated ingestion creates no duplicates.

**Elasticsearch** (`navsearch/es_index.py`), three indices with `dynamic: strict` mappings:

| Index | Record id | Fields |
|---|---|---|
| `lab3-l0` | document_id | document_id, path, folder, title, description, content_hash, l1_ref, l1_status, n_sections, n_fragments, pages, n_lines, indexed_at |
| `lab3-l1` | document_id | the L0 fields + summary, keywords, structure_text (section titles + summaries), sections (stored, not indexed), embedding (dense_vector 2048, cosine, HNSW) |
| `lab3-l2` | fragment_id | fragment_id, document_id, section_id, section_title, ordinal, start_line, end_line, page_start, page_end, text, tokens, prev_id, next_id, path, folder, title, content_hash, embedding |

Text fields use the `english` analyzer with a `standard` sub-field (`.std`) so exact tokens such as
`ERR-CKPT-4471` also match. Writes go through the MCP server (`index_levels`), reads through
in-process tools. The Lab 1 excerpt index (`lab3-excerpts`) and its MCP tools are still available.

## 5. Embeddings

| Setting | Value (pinned in `.env.example`) |
|---|---|
| provider / endpoint | NVIDIA NIM `https://integrate.api.nvidia.com/v1/embeddings` (`EMBED_PROVIDER=nvidia`) |
| model | `nvidia/nemotron-3.5-embed-1b` (`EMBED_MODEL`), 2048 dims (`EMBED_DIMS`) |
| input types | `passage` for L1/L2 records, `query` for search queries; `truncate=END`; batches of 16 |
| L1 vector text | title + description + summary + section titles/summaries |
| L2 vector text | section title + fragment text |
| ES vector field | `dense_vector`, `similarity: cosine`, `index: true` (ES 8.19 default `int8_hnsw`, m=16, ef_construction=100) |
| cache | `.harness/embeddings.db`, key sha256(model, dims, input type, text): re-indexing unchanged text makes no API calls |
| tests | `EMBED_PROVIDER=hash` (deterministic feature hashing, 64 dims) - offline only, not semantic |

The older NVIDIA embedding models (`nv-embedqa-e5-v5`, `llama-3.2-nv-embedqa-1b-v2`, `bge-m3`) are
end-of-life on the endpoint (HTTP 410), which is why `nemotron-3.5-embed-1b` is used. Changing the
model or dimensions requires recreating the level indices.

## 6. Ingestion agent

`python -m navsearch.cli ingest --folder <folder> [--task-id ID] [--goal TEXT]` creates (or resumes) a
harness task of kind `ingest`. It is the Lab 1 organizer agent run inside the Lab 2 harness:

* tools: Lab 1 `ls`, `cat`, `head`, `grep`, `move`, `catalog_list/get/update`, `load_skill`; Lab 2
  `doc_outline`, `read_pages`, `read_lines` (large files); Lab 3 `inspect_document` (structure hints),
  `write_l1`, `ingest_status`, `finish_ingestion`, `update_progress`; MCP `index_levels`,
  `levels_status`, `index_status`.
* skills: `organize_files` (Lab 1, required by `move`) and `ingest_corpus` (required by `write_l1`).
* completion is decided by code: `ingest_status` compares the source folder, the catalog, `levels/` and
  the Elasticsearch L2 counts per document; `finish_ingestion` is refused while anything is left.
* guardrails specific to ingestion: a batch gate (`inspect_document` refuses new files while 6
  inspected documents are not built - added after the first attempt surveyed the whole folder and
  lost it at compaction), the Lab 2 no-progress monitor (`move`/`write_l1`/`index_levels` count as
  progress), `INVALID_L1` validation errors the agent must fix.
* embedding usage reported by the MCP server is charged to the task (`embed_calls`, `embed_tokens`).

## 7. Search and navigation tools

All tools take `level` = `L1` or `L2` and an optional scope (`folder`, `document_ids`) and return ids,
the matching text and how to open the location. Results are sized to the harness per-call cap; a
cursor continues - page size bounds one response, never the total.

| Method | L1 | L2 | Implementation |
|---|---|---|---|
| full-text `search_fulltext` | titles, keywords, description, summary, structure (multi_match, BM25) | fragment text (+ section title) | Elasticsearch; ranked by score, `search_after` cursor, exact `total_matches` |
| grep `search_grep` | literal/regex over the rendered L1 record -> document_id + L1 location (`summary`, `section ...#s03 title [L12-30 p2-3]`) | literal/regex over the original source files -> document_id, line, page, fragment_id | Python scan in path/line order, complete, offset cursor; not ranked retrieval |
| vector `search_vector` | kNN over L1 embeddings | kNN over fragment embeddings | Elasticsearch `knn` with scope filter, top-k (k <= 20) |

Navigation: `l0_list` -> `l1_open` -> `l2_read`, always by id. `l1_open` labels the summary
"NOT evidence"; conclusions cite L2 (`document_id fragment_id Lx-y`).

**Exhaustive tool set (no top-k).** The exhaustive agent does not get `search_vector` or the ranked
`search_fulltext`. It gets:

| Tool | Behaviour |
|---|---|
| `scope_open(folder, document_ids)` | fixes the finite scope from L0 and registers every L2 fragment in the durable `scope_items` table (frozen; cannot change during the traversal) |
| `scope_next()` | full text of the next unvisited fragments in reading order (as many whole fragments as fit), marks them visited |
| `scope_status()` | visited/pending per document, unvisited line ranges, traversals |
| `grep_all(pattern, level)` | grep over the whole scope, every match, cursor until null |
| `fulltext_all(query, level)` | ES match sorted by path/ordinal, not by score, exact total, `search_after` until null |
| `record_finding(fragment_id, quote, ...)` | quote verified against the fragment |
| `finish_traversal(summary)` | refused until every fragment is visited and every started traversal has been read to the end |

On a budget stop the runner stores a partial result with processed/remaining documents and line
ranges; `resume` continues from the first unvisited fragment with the same counters.

## 8. Agents: prompts, skills and tool sets

| Agent | Prompt (in `navsearch/profiles.py`) | Tools |
|---|---|---|
| ingest | `INGEST_PROMPT` + skills `ingest_corpus`, `organize_files` | section 6 |
| main | `MAIN_PROMPT` + `SEARCH_RULES` | `l0_list`, `l1_open`, `l2_read`, `search_fulltext`, `search_grep`, `search_vector`, `delegate_deep_search`, `delegate_exhaustive_search`, `subtask_status`, `subtask_result`, `cancel_subtask` |
| deep | `DEEP_PROMPT` + `SEARCH_RULES` | navigation + the 6 search combinations + `cite_evidence`, `update_progress`, `finish_investigation` |
| exhaustive | `EXHAUSTIVE_PROMPT` | `l0_list`, `l1_open`, `l2_read`, `scope_open`, `scope_next`, `scope_status`, `grep_all`, `fulltext_all`, `record_finding`, `finish_traversal` |

Completion criteria are checked in code: deep needs >= 2 search rounds and >= 1 verified evidence
record, and every conclusion's evidence ids must exist (unsupported conclusions are listed as such);
exhaustive needs full coverage (above). The main agent's answers are checked after each turn: every
cited `doc-...#fNNN Lx-y` must exist and the lines must lie in that fragment (`citation_check` in the
trace and in `reports/main/conversation.md`, which also names the fragment that really holds the lines
of an invalid citation). Deep search must search: after 6 navigation reads, `l1_open`/`l2_read` are
refused (`SEARCH_FIRST`) until it has made 2 search rounds.

## 9. Delegation and execution mode

**Subagents are non-blocking and run as separate processes, not DeepAgents.** `delegate_deep_search`
/ `delegate_exhaustive_search` take the main agent's natural-language assignment (plus optional
folder hint) and:

1. create a child harness task (`parent_task_id`, `corpus_id`, the assignment as goal, limits from
   `limits/<kind>.json` capped by the parent's remaining tokens/calls);
2. start a detached worker process `python -m navsearch.cli worker <task_id>` and return the
   `task_id` immediately (before any subagent step).

The subagent has its own system prompt, tools, LangGraph thread (context) and checkpoints. The main
agent keeps answering the user; `subtask_status` shows progress, `subtask_result` returns `status,
answer/conclusions, evidence references (document_id, fragment_id, lines, quote), open questions,
usage` and for exhaustive tasks `coverage, covered_documents, uncovered (remaining ranges),
traversals`. At the start of each user turn the harness tells the main agent which subtasks finished.

**Budget roll-up:** every counter a subtask spends (`llm_calls`, tokens, tool calls, embeddings, ...)
is also added to the parent in the same SQLite transaction; `try_consume` refuses a step when the
parent's limit would be exceeded and the window/budget guard checks the smallest remaining token
budget over the task and its ancestors. A subtask can be paused, cancelled (`cancel main` cascades)
or resumed in a new process like any harness task.

## 10. Harness: budgets, guardrails, checkpoints

Everything from Lab 2 applies unchanged (see `../lab2/README.md`): window enforcement before every
model call (estimate + 10% margin <= working limit - output reservation), hook compaction
(`abefore_model`) with pinned facts, per-call and per-step tool-output caps with artifact offloading,
atomic budgets, timeouts/retries, cross-process pause/cancel within ~1 s, durable checkpoints and
crash-window repair. Lab 3 limits (`limits/*.json`):

| Agent | working limit | output reservation | max tokens | model calls | tool calls | per-call / per-step tool output |
|---|---|---|---|---|---|---|
| ingest | 64,000 | 8,192 | 6,000,000 | 220 | 1,200 | 3,000 / 9,000 |
| main | 48,000 | 4,096 | 9,000,000 (incl. subtasks) | 400 | 1,500 | 2,500 / 6,000 |
| deep | 48,000 | 8,192 | 1,500,000 (capped by parent) | 60 | 300 | 2,500 / 6,000 |
| exhaustive | 48,000 | 4,096 | 2,500,000 (capped by parent) | 100 | 400 | 4,000 / 8,000 |

Pause/resume/cancel work across processes (`python -m navsearch.cli pause|cancel TASK` is seen by the
running process within ~1 s; `resume TASK` continues from the checkpoint with all counters). Limits can
be raised between runs (`limits TASK --set key=value`); nothing the agent reads can change them.

## 11. CLI reference

```
python -m navsearch.cli prepare [--fresh]                      copy fixtures/corpus/input -> workspace/input
python -m navsearch.cli ingest --folder F [--task-id ID] [--goal TEXT]   agentic ingestion (resumes/reruns ID)
python -m navsearch.cli chat [--session main]                  conversational main agent
python -m navsearch.cli ask "..." [--session main]             one turn (each call is a new process)
python -m navsearch.cli delegate --parent main --kind deep|exhaustive --assignment "..." [--folder F] [--set k=v]
python -m navsearch.cli tasks | status ID | resume ID | pause ID | cancel ID | limits ID --set k=v | report ID
python -m navsearch.cli levels                                 L0 summary + ES counts (syncs ES L0)
python -m navsearch.cli manifest                               freeze fixtures/MANIFEST.json
python -m navsearch.cli worker ID                              internal: detached subagent process
```

## 12. Results and verification

All runs below used the real model (Nemotron 3.5 Super through NVIDIA NIM) and real embeddings;
`traces/verify.txt` re-checks them from the durable state, Elasticsearch and the traces (no LLM).

**`scripts/verify_lab3.py`: PASS 70 / FAIL 1** (the one FAIL is a model omission, explained below).
**Tests:** `pytest tests` - 13 passed (offline: scripted models, hash embeddings, real ES + MCP).

**Re-run from a clean copy (2026-12-04).** `uv` install; `gen_corpus.py` reproduced the corpus
byte-identically; `pytest` 13 passed; `scenario_ingest.sh` ran end to end (cross-process pause at 15 L1
records, resume, rerun with identical counts, new-files folder: 48 documents / 334 fragments, the frozen
manifest's 44 document ids reproduced exactly); `reindex_idempotency.py` PASS; `scenario_search.sh` and
`scenario_followup.sh` completed; verify 61 PASS / 1 FAIL (7 of 120 citations named the neighbouring
fragment). The three "clean-copy re-run" rows under "Problems found" come from this run.

### Corpus levels (after initial + new-files ingestion)

| Level | Records | Storage |
|---|---|---|
| L0 | 48 documents in 9 folders: search 13, storage 7, checkpointing 6, distributed 5, meetings 5, ml 5, projects 5, instructions 1, unsorted 1 (empty file) | `levels/l0.json`, ES `lab3-l0` = 48 |
| L1 | 47 records, 317 sections | `levels/l1/`, ES `lab3-l1` = 47 |
| L2 | 341 fragments (all text) | `levels/l2/`, ES `lab3-l2` = 341 |

verify: every fragment's text equals its file lines; every non-blank line is in a fragment; ids
unique; prev/next chain consistent; ES ids = disk ids; ES text = disk text (sampled); frozen manifest =
catalog.

### Task counters

| task | kind | parent | status | runs | model calls | tool calls | tokens (in+out) | compactions | search rounds | evidence / findings |
|---|---|---|---|---|---|---|---|---|---|---|
| ingest-initial | ingest | - | completed | 4 | 75 | 266 | 1,639,635 | 7 | - | - |
| ingest-new-files | ingest | - | completed | 1 | 11 | 30 | 146,961 | 0 | - | - |
| main | main | - | idle | 18 turns | 182 (95 own + 87 subtasks) | 457 | 3,102,011 (incl. subtasks) | 10 | 36 | - |
| main-deep01 | deep | main | completed | 2 | 30 | 140 | 568,693 | 4 | 2 | 46 |
| main-deep02 | deep | main | completed | 1 | 11 | 49 | 187,144 | 1 | 3 | 16 |
| main-exha03 | exhaustive | main | completed | 2 (partial -> resume) | 28 | 88 | 475,834 | 3 | - | 57 |
| main-exha04 | exhaustive | main | completed | 1 | 18 | 33 | 268,797 | 2 | - | 17 |

Every model call of every task was window-checked (estimate + margin <= admissible input; the
calibrated estimator was >= the provider-reported input on every call), every tool result was within
its cap (oversized ones offloaded to artifacts), and every compaction ended below the admissible input.

### Scenario results

| Scenario | Expected evidence | What happened (trace) |
|---|---|---|
| Reuse of Labs 1-2 | ingestion reuses Lab 1 organizer/catalog/MCP and Lab 2 harness; restart resumes progress and spending; no duplicates | `ingest-initial` ran in 4 processes: run 1 paused from another process (after the first batch hit the 4,096-token output cap - the reservation was raised to 8,192 for the next run), run 2 resumed with 27 checkpointed messages and 7 calls already counted and was paused again from another process at 15 L1 records (25 calls, 455,859 tokens), run 3 resumed and completed (72 calls), run 4 re-ran the same folder -> `levels_after_initial.json` and `levels_after_rerun.json` are identical. `reindex_idempotency.py`: rebuilding and re-indexing all 47 documents -> 47 x `unchanged`, ES counts and L2 id set identical, 0 embedding API calls (388 cache hits). |
| Content-dependent ingestion | the agent's choices differ per document | 43 `write_l1` successes, 18 `INVALID_L1` rejections fixed by the agent (uncovered lines / overlaps). Examples: the 64-page manual: 73 detected headings -> 9 chapter sections, 33 fragments (via `doc_outline`); `ir_ranking_bm25_notes.txt` and `sprint_review_2026-10-16.txt` without headings -> 5 and 6 agent-made sections; `transformers_attention.md` 5 headings -> 4 sections; `storage_review_meeting.txt` filed under meetings (content) although it is about storage. |
| New-file CLI ingestion | new documents in L0/L1/L2 and ES; old corpus stays; no duplicates | `ingest --folder new_files --task-id ingest-new-files`: 4 files -> existing folders (checkpointing, search, meetings), 44 -> 48 documents, 316 -> 341 fragments; the new code `ERR-CKPT-5120` was then answered by the main agent from `doc-fa60f02bad#f008`. |
| L0 -> L1 -> L2 | select from L0, inspect L1, open L2; ids/positions match; summary not presented as a quote | follow-up turn: `search_grep(level=L1, "RFC-0042")` -> 3 L1 matches (title, summary, section s01 summary) -> `l1_open(doc-d778716962)` -> `l2_read(section s02)` lines 5-11 quoted from L2; `l1_open` output labels the summary "NOT evidence". |
| Six search combinations | full-text, grep, vector on L1 and L2 with control matches | all six used by the main agent (and deep): full-text L1/L2 found the RFC document first; grep L2 `ERR-CKPT-4471` -> `doc-09724d9b05` line 50 / `#f008`; vector L2 for the paraphrase "Do confirmed writes persist if the machine unexpectedly shuts down?" -> Marlin fragment `#f003` ("acknowledged writes survive a sudden loss of power"). The exhaustive agent has no vector / ranked tool (test + verify). |
| Main agent and conversation | direct answers, context for a follow-up, L2 citations or "insufficient evidence" | 18 turns in 18 processes (history from the checkpointer, 10 compactions); follow-up "And what should an operator do about it?" resolved from context; "Under which license is Kestrel KV released?" -> "Insufficient evidence in the corpus" after grep/full-text searches; 237/237 citations valid (fragment exists, lines inside it). |
| Deep + natural-language delegation | textual assignment, own context, >= 2 rounds, level navigation, main uses the evidence | `main-deep01` received the main agent's own wording ("Investigate all checkpoint approaches ... identify (1) ... (4) ...") and ran in a detached process while the user asked about Raft; it read 8 documents, saved 46 verified evidence records. Its `finish_investigation` was first rejected (see limitations), it stopped `paused` with a partial result, and was later resumed in a new process and completed. `main-deep02` (storage limitations) completed with 16 evidence records. |
| Untruncated exhaustive traversal | finite scope, control mentions beyond the first page, every document/L2 part visited, no top-k | `main-exha04` (main agent's choice for "Check every document in the storage folder - nothing may be missed"): scope = 7 documents / 87 fragments, 87/87 visited, 17 findings = all 15 marked mentions incl. manual pages 41, 57, 62 + both unmarked drawbacks (incl. page 49, which deep search `main-deep02` had missed). No vector/ranked search in the trace. |
| Partial and resume | small budget -> partial with processed/remaining; resume with cursor/counters; complete only after the whole scope | `main-exha03` with `max_model_calls=6`: paused -> partial result `coverage 25/87 visited, 2/7 documents complete` + remaining line ranges per document; limits raised, `resume` in a new process continued at fragment 26 with calls 6 -> 28; completed with 87/87. |
| Non-blocking call | launch returns task_id before completion; main answers another turn; checks status; gets results | `delegate_deep_search` returned `main-deep01` immediately; the next two user turns ("what happens when the Raft leader disappears?", "is it finished?") were answered while the subtask ran ("[harness] subtask updates: still running: main-deep01"); the result was fetched later with `subtask_result`. |
| Guardrails and volume | context/output/budget/root limits for main and subagents; large outputs as artifacts; subagent spending counts toward the parent | main: 10 of 147 tool results offloaded to artifacts; parent usage = own 95 calls + 87 subtask calls (verify checks roll-up for every parent); subtask limits capped by the parent's remaining budget; file tools still refuse paths outside the workspace and `.harness/`. |

**The one verify FAIL.** `main-exha03` (the resumed exhaustive run) visited the fragment with
`LIM-14` (manual page 41, `doc-d388254069#f022`, visited in run 2) and recorded 8 findings from that
batch, but not `LIM-14` itself; no compaction intervened (checked in the trace). The coverage registry
proves the text was read; the omission is the model's. `main-exha04` found all 17 mentions. A
deterministic `grep_all` cross-check for marker patterns (available to the agent, optional) would
catch such omissions; making it mandatory is not generic, so it is left to the assignment.

### Problems found in the real runs and fixed

| Observed | Fix |
|---|---|
| First ingestion attempt surveyed all 44 files (41 `head` + 10 `cat` in two steps) and was stopped by the Lab 2 no-progress monitor | `move`/`write_l1`/`index_levels` count as progress; ingestion read thresholds raised; batch gate in `inspect_document` (max 6 inspected-but-unbuilt documents); skill and prompt ask for end-to-end batches. The aborted attempts are kept in `traces/dev/`. |
| The agent sorted everything into Lab 1's generic folders (courses/projects/meetings) | the user's request now names topic folders (`--goal`) - Lab 1 already lets the user dictate the structure |
| `finish=length` with thinking enabled (4,096 output tokens) for batches of `write_l1` calls and long answers | output reservation 8,192 for ingest, main and deep |
| `finish_investigation` rejected: `open_questions` sent as a bulleted string; the reason was cut off because ToolNode echoes all arguments first | finish tools accept strings or lists; ToolGuard rewrites argument-validation errors to the reason only (`INVALID_ARGUMENTS`) - regression test added |
| Main agent's reads blocked by the no-progress monitor (it has no evidence tool) -> it delegated instead | main session exempt from read blocking (per-turn answers); block message names the right tools |
| Main agent sent "read every storage document" to deep search | prompt + tool descriptions: completeness requests must use the exhaustive agent; the follow-up turn chose it |
| grep with `a|b` and `regex=false` returned 0 | grep result hints `regex=true` when a literal pattern contains regex characters |
| ES L0 lacked the empty document (no L1 -> never indexed) | `sync_l0` at the end of ingestion and in `levels` |
| clean-copy re-run: a deep agent read whole documents with batches of `l2_read`, never searched, and ran out of budget before its finish check (1 search round) | `SearchFirst` middleware (reads refused until 2 search rounds after 6 free reads); deep budget 60 calls / 300 tool calls / 1.5M tokens; resumed run then made 5 search rounds |
| clean-copy re-run: 7 of 120 main-agent citations named the neighbouring fragment of the right line | the citation check now names the fragment that holds the lines in `conversation.md` |
| clean-copy re-run: `scenario_followup.sh` resumed a subtask stopped on its budget without raising the limit | the script raises the deep limits before `resume` |
| embedding usage from the MCP server was not charged (content blocks, escaped JSON) | parser fixed + test; ingestion runs above predate the fix: their embedding volume is 388 passage vectors (cache) in ~47 batched calls, not in the task counters |

## 13. Traces and outputs

| Path | Content |
|---|---|
| `traces/<task_id>/runNN-*.jsonl` / `.md` | per process run: window checks, model calls (estimate vs actual), tool calls/results with caps, compactions, searches (method, level, mode, totals), `scope_next` progress, delegations, citation checks |
| `traces/<subtask>/worker.log` | stdout of the detached worker process |
| `traces/ingest-initial.run{1,2,3}.log`, `.rerun.log`, `ingest-new-files.log` | ingestion console output; `ingest-initial.status_before_run3.txt` = status after the 2nd cross-process pause |
| `traces/levels_after_{initial,rerun,new_files}.json` | L0/ES counts at each stage |
| `traces/scenario_search.log`, `scenario_partial_resume.log`, `scenario_followup.log` | the conversation scenarios |
| `traces/reindex_idempotency.txt`, `traces/verify.txt`, `traces/counters.md` | checks and counters |
| `outputs/` | tracked copy of `workspace/levels/` (L0/L1/L2), `workspace/reports/` and `workspace/catalog.json` - `workspace/` itself is git-ignored |
| `workspace/reports/main/conversation.md` | every main-agent turn with its citation check |
| `workspace/reports/<task>/result.json`, `final_report.md`, `partial_report.md` | subtask results returned to the main agent |
| `workspace/levels/`, `workspace/catalog.json`, `fixtures/MANIFEST.json` | L0/L1/L2, catalog, frozen manifest |
| `traces/dev/` | aborted development attempts (not part of the results) |

Turns 10-11 of `conversation.md` show the compaction summary instead of the user's text (logging bug,
fixed afterwards; the actual user messages are in `traces/scenario_search.log`). No API keys appear in
traces, reports, levels or fixtures (checked by verify).

## 14. Limitations

* Model omissions. Coverage is enforced by code, recording a finding is not: `main-exha03` read but
  did not record one of 17 mentions. Deep search is ranking-based by design and missed an unmarked
  mention on page 49 that exhaustive search found.
* Cross-document reasoning depends on the model. In one turn the main agent answered the Project
  Heron question from the Heron document alone and missed the Tern limitation ("partial step is lost");
  the deep agent found it.
* Generated corpus. Documents are assembled from sentence banks: realistic structure, repetitive
  prose (sentences recur across documents, which makes some answers list many near-identical quotes).
* Execution runtime. Subagents are detached OS processes coordinated through SQLite, not
  DeepAgents/LangGraph Platform background runs; there is no push notification - the main agent
  learns about finished subtasks at its next turn or via `subtask_status`. A crashed worker leaves its
  task `running` until `resume` is called.
* grep scans files in Python (fine for this corpus; a large corpus would need an index-backed
  literal search). Vector search uses ES' default int8-quantized HNSW (approximate).
* New-file ingestion expects the folder inside the workspace; files are moved (Lab 1 semantics),
  so "repeating unchanged inputs" means re-running the task (nothing left) or re-indexing (all
  `unchanged`). Replacing/deleting documents and version management are out of scope (as allowed).
* Cost. About 5.2M tokens for all runs: ingestion 1.79M, conversation incl. subtasks 3.10M,
  discarded ingestion attempts in `traces/dev/` 0.34M. NVIDIA NIM returned no rate-limit or other
  errors (0 failed model attempts in all traces).
