# Lab 4 - Temporal: automatic ingestion and corpus topic reports

Two tasks are automated with Temporal on top of Labs 1-3, without new agent loops, a custom
scheduler or a task queue of our own:

1. New files -> ingestion. A detector watches `workspace/input/`; for complete new files it starts
   `IngestWorkflow`, which runs the Lab 1 organizer / Lab 3 ingestion agent inside the Lab 2 harness:
   files are organized into `data/<topic>/` and added to L0/L1/L2 and Elasticsearch. No CLI call per file.
2. Periodic corpus topic report. A Temporal Schedule starts `TopicReportWorkflow`: freeze the
   L0 document list (reports excluded), a harness agent reads every L1, groups and merges topics and
   confirms them with L2 quotes, and a deterministic step publishes `data/_reports/topics_<run>.md` as an
   L0 document (catalog + L1/L2 + Elasticsearch + `levels/reports.json` history and latest pointer).

Results are in [section 9](#9-results). Model: `nvidia/nemotron-3.5-super-vl-120b-a12b` (NVIDIA NIM),
embeddings `nvidia/nemotron-3.5-embed-1b` - unchanged from Lab 3.

## Contents
1. [Quick start (Docker)](#1-quick-start-docker)
2. [Architecture](#2-architecture)
3. [Task 1: detection and ingestion](#3-task-1-detection-and-ingestion)
4. [Task 2: scheduled topic reports](#4-task-2-scheduled-topic-reports)
5. [Retries, timeouts, idempotency](#5-retries-timeouts-idempotency)
6. [Reuse of Labs 1-3 and harness limits](#6-reuse-of-labs-1-3-and-harness-limits)
7. [Commands](#7-commands)
8. [Test data](#8-test-data)
9. [Results](#9-results)
10. [Traces and outputs](#10-traces-and-outputs)
11. [Limitations](#11-limitations)

## 1. Quick start (Docker)

Requirements: Docker Desktop, Python 3.11 with `uv`, an NVIDIA NIM API key.

```bash
cd lab4
cp .env.example .env                                   # set LLM_API_KEY
docker compose up -d                                   # Elasticsearch 8.19.3 :9200 + Temporal 1.10.0 dev server :7233, UI :8233
docker compose ps                                      # wait until both are (healthy), 1-2 min on first start
# port 9200 is used by every lab's compose file: run `docker compose down` in the other lab first
uv venv .venv --python 3.11
uv pip install --python .venv/Scripts/python.exe -r requirements.txt    # pinned (Lab 3 pins + temporalio 1.36.1)
.venv/Scripts/python -m automation.cli prepare --fresh                  # empty workspace + lab4-l0/l1/l2 indices

# three long-running processes (separate terminals)
.venv/Scripts/python -m automation.cli worker          # Temporal Worker: workflows + activities
.venv/Scripts/python -m automation.cli detector        # watches workspace/input
.venv/Scripts/python -m automation.cli schedule create --every 15m      # topic report Schedule (overlap SKIP)

cp fixtures/initial/* workspace/input/                 # corpus arrives -> ingested automatically
```

Then follow the demo in `scripts/demo_lab4.md` (adds files during execution, restarts the worker, adds a
new-topic file, injects failures) and check everything with `python scripts/verify_lab4.py`.
Temporal Web UI: <http://localhost:8233> (workflows, histories, activity attempts, the schedule).
On Linux/macOS use `.venv/bin/python`.

`docker compose` runs the services (Temporal Service, Elasticsearch). The Worker and the detector run
from the pinned venv like the agents of Labs 1-3 (they need the `.env` key and the workspace on disk).

## 2. Architecture

```
 user copies files ──► workspace/input/ ──(detector: stable size+mtime, atomic rename)──► inbox/<batch>/
                                                   │ start IngestWorkflow id=ingest-<ws>-<batch>
                                                   ▼
 Temporal Service (docker) ◄──── Worker (venv) ── IngestWorkflow ── activity ingest_batch
                                    │                                 └─ harness task auto-ingest-<batch>
                                    │                                    (Lab 1 organizer + Lab 3 ingest profile,
                                    │                                     MCP index_levels -> ES lab4-l0/l1/l2)
                                    │                               ── activity verify_batch (catalog/L1/ES check)
                                    │                               ── activity record_batch
   Schedule topic-report ──────────►│ TopicReportWorkflow  id = topic-report-<scheduled time>  (= run id)
   (every 15m, overlap SKIP)        │   ── freeze_scope     L0 snapshot -> scope registry (reports excluded)
                                    │   ── run_topic_agent  harness task topics-<run> (profile "topics")
                                    │   ── publish_report   data/_reports/topics_<run>.md -> catalog, L1/L2, ES, L0
```

* Workflows only coordinate; every LLM call, MCP/Elasticsearch call and file operation runs in an
  Activity. Workflow inputs/outputs are ids and small dicts (reports and texts stay on disk).
* Agent activities run the existing harness `run_task` for a fixed task id on one long-lived agent
  event loop in the worker and heartbeat every 10 s (heartbeat timeout 60 s).

## 3. Task 1: detection and ingestion

`automation/detector.py` (Temporal does not watch the filesystem):

| Step | Rule |
|---|---|
| scan | every `DETECTOR_SCAN_INTERVAL_S` (5 s) list `input/` recursively; ignore hidden files and `*.tmp`, `*.part`, `*.crdownload`, `*.partial`, `*.swp` |
| completion | a file is complete when size and mtime are unchanged for `DETECTOR_STABLE_SCANS` (2) consecutive scans and it can be opened - files written slowly or via temp-file + rename are never read half-written |
| duplicates | a file whose sha256 equals a catalogued (or already staged) document is moved to `inbox/_duplicates/` and logged - never lost, never ingested twice |
| batching | new complete files form one batch: `batch_id = b + sha256(content hashes)[:10]`; moved by atomic rename into `inbox/<batch_id>/` |
| start | `IngestWorkflow(batch_id)` with workflow id `ingest-<workspace tag>-<batch_id>` and id-reuse policy `ALLOW_DUPLICATE_FAILED_ONLY`: a repeated event while running or after success is rejected by Temporal |
| restart | on start the detector re-submits every staged batch that is not `indexed`; files still in `input/` are found by the next scan |

`IngestWorkflow`: `ingest_batch` (agent, up to 3 attempts, 2 h start-to-close, 60 s heartbeat) ->
`verify_batch` (deterministic: each file catalogued in `data/`, L1 built, ES L2 count = fragments) ->
`record_batch`. An incomplete batch fails the workflow (non-retryable), so a replayed event or detector
restart can start it again; a complete one returns `indexed`. Status per batch and file is kept in
`.harness/automation.db` (`python -m automation.cli status`).

The ingestion agent is the Lab 3 `ingest` profile (Lab 1 file tools, catalog, `organize_files` +
`ingest_corpus` skills, MCP `index_levels`) with the batch folder as its source folder.

## 4. Task 2: scheduled topic reports

| Step | Implementation |
|---|---|
| Schedule | `automation.cli schedule create --every 15m`: interval spec (configurable, `TOPIC_SCHEDULE_EVERY`), action `TopicReportWorkflow`, overlap policy SKIP (a period whose predecessor still runs is skipped), catch-up window 1 min |
| run id | the workflow id Temporal assigns to a scheduled run (`topic-report-<scheduled time>`); stable across activity retries and replays |
| freeze | `freeze_scope`: L0 records with `kind != report` and a built L1 -> one scope-registry row per document in the harness task `topics-<run>`; idempotent on retry. Files ingested after this moment go to the next report |
| analysis | harness profile `topics` (`automation/topics_profile.py`): `topic_scope_next` returns the L1 of unread documents (durable registry), `l1_open`/`l2_read` and the 6 search tools limited to the frozen scope, `record_topic` (quotes verified against L2), `remove_topic`, `list_topics`, `finish_topics` (refused until every document's L1 was read and every document is in a topic or listed as unassigned with a reason) |
| publish | `publish_report` (deterministic, `automation/reports.py`): render Markdown from the stored result -> `data/_reports/topics_<run>.md` -> catalog `register_external` (idempotent by path) -> L1/L2 from the report's headings -> ES index -> `levels/reports.json` (history + latest) -> `levels/l0.json` (`reports` block, `kind: report`) |
| partial | if the agent stops (budget/deadline) or its activity exhausts retries, the report is still published but labelled PARTIAL with the unread documents and the stop reason |

Report contents: status, run id / workflow id / scheduled time, corpus snapshot (frozen documents,
L1 read), harness task counters, summary, topics (description, document ids and paths, L2 quotes with
fragment id and lines), documents not covered with reasons, and a coverage table per document.

## 5. Retries, timeouts, idempotency

| Activity | Timeouts | Retries | Idempotency key / rule |
|---|---|---|---|
| `ingest_batch` | start-to-close 2 h, heartbeat 60 s | 3 attempts, 5 s backoff x2 (max 1 min) | harness task `auto-ingest-<batch>`: a retry resumes it from its checkpoint (counters kept); `write_l1` on an unchanged file is `unchanged`; ES ids = document/fragment ids |
| `verify_batch`, `record_batch` | 5 min / 1 min | 5 attempts | read-only / upsert by batch id |
| `freeze_scope` | 5 min | 5 attempts | harness task `topics-<run>` created once; scope rows `INSERT OR IGNORE` |
| `run_topic_agent` | 1 h, heartbeat 60 s | 3 attempts | same harness task; resumed, budget not reset |
| `publish_report` | 10 min | 5 attempts | one file path per run id (rewritten only if content differs), catalog by path, L1 `unchanged`, history keyed by run id |

A harness run that ends with an exception raises from the activity (Temporal retries; the retry
resumes the same harness task). A budget stop is not retried: the result is recorded as partial.
Fault injection for the demo: `workspace/automation/faults.json` (`ingest_batch.fail_attempts`,
`publish_report.fail_after_write_attempts`, `topics_limits` overrides).

## 6. Reuse of Labs 1-3 and harness limits

| From | Used as |
|---|---|
| Lab 1 | file tools, `move`, catalog with stable `document_id`, skills, MCP Elasticsearch server (`index_levels`) |
| Lab 2 | harness runner (checkpoints, resume, budgets, window checks, compaction hook, tool-output caps, artifacts, pause on cancellation) - every agent activity is a harness task |
| Lab 3 | L0/L1/L2 levels, ES level indices, ingestion profile, navigation and search tools, `NavTools` (scope-restricted for the topic agent) |
| Lab 4 new | `automation/` (detector, workflows, activities, topics profile, report publication, CLI), `levels/reports.json`, `kind: report` in L0 |

Limits (`limits/*.json`): ingest - 64k working context, 8,192 output reservation, 6M tokens, 220 calls;
topics - 48k working context, 8,192 output, 1.5M tokens, 60 calls. Directory containment, context
window, tool output and budget guards of Lab 2 apply unchanged inside every activity.

## 7. Commands

```
python -m automation.cli prepare [--fresh]                 workspace + level indices
python -m automation.cli worker                            Temporal Worker (task queue lab4-agents)
python -m automation.cli detector [--once]                 new-file detector
python -m automation.cli schedule create [--every 15m]     create the Schedule
python -m automation.cli schedule describe|pause|unpause|trigger|delete
python -m automation.cli status                            batches, files, reports, recent workflows, L0 counts
python -m automation.cli reports                           report history + latest pointer (L0)
python -m automation.cli open-latest                       L0 latest report -> L1 structure -> first L2 fragment
python -m automation.cli replay-event BATCH_ID             re-send an ingestion event (duplicate test)
python -m navsearch.cli status TASK_ID | tasks             harness task status (Lab 3 CLI)
docker exec lab4-temporal temporal workflow list|describe|show --address 127.0.0.1:7233 ...
python scripts/slow_write.py SRC workspace/input [--tmp-rename]   write a file slowly (completion check)
python scripts/verify_lab4.py                              checks -> traces/verify.txt
python -m pytest tests -q                                  end-to-end test (real Temporal + ES, fake models)
```

## 8. Test data

* `fixtures/initial/` - 14 documents (search, storage, checkpointing, distributed systems, ML) from the
  Lab 3 corpus; they reach the system only through `input/`.
* `fixtures/arrivals/` - 2 files added while the system runs (one written slowly in chunks, one via
  `.tmp` + rename).
* `fixtures/new_topic/gpu_cluster_energy_efficiency.md` - a document on a new subject (GPU cluster energy),
  added after the first report.

## 9. Results

Recorded on 2026-12-04 (UTC) with the real model, Temporal 1.32.2 server (CLI image 1.10.0) and the
procedure in `scripts/demo_lab4.md`. `scripts/verify_lab4.py`: PASS 34 / FAIL 0 (`traces/verify.txt`).
**Test:** `pytest tests` - 1 end-to-end test (real Temporal + ES, scripted agents) passes.

| Scenario | Expected | What happened |
|---|---|---|
| Automatic ingestion | files in input -> Workflow -> data, L0/L1/L2, search, without a manual indexer call | 14 corpus files copied into `input/` -> batch `b7a42113dd6` -> `IngestWorkflow` -> 14 documents in 5 topic folders, 102 L2 fragments. Later, 2 files added during execution (one written in 8 chunks over 20 s, one via `.tmp` + rename): the detector staged them only after both writes ended (14:06:01 / 14:05:59 -> batch at 14:06:08) -> batch `b0e7bd1276f`. The new-topic file -> batch `bf88eb1e9f9`. All 3 batches `indexed`: every file in `data/`, L1 built, ES L2 count = fragment count. |
| Duplicate / restart | repeated event, worker restart during processing; no loss, no duplicates; Workflow ID, attempts, harness continuation | replayed event during the run -> `duplicate` (workflow id taken). Worker killed (`taskkill /F`) after 6 model calls of the ingestion agent -> Temporal `ingest_batch` attempt 2 after `activity Heartbeat timeout` -> harness task `auto-ingest-b7a42113dd6` run 2 restored 26 checkpointed messages with the 6 calls already counted, completed with 22 calls. A copy of an indexed file dropped into `input/` -> recognised as `doc-5e531cfb51`, kept in `inbox/_duplicates/`, not ingested. Catalog: 21 entries, all content hashes unique. Detector restart: re-submitted the one unfinished batch. |
| Schedule | >= 2 Schedule runs, each one report at L0 | Schedule `topic-report`, every 15 min, overlap SKIP: runs 14:15, 14:30, 14:45, 15:00 -> 4 reports `data/_reports/topics_topic-report-2026-12-04-<hhmm>00Z.md`, 4 history entries in `levels/reports.json`, latest pointer -> 15:00. A manual `trigger` while the 14:30 run was active was skipped (`skipped_overlap: 1`). |
| Corpus growth | a new-topic file after report 1 is in the next report; older reports kept | `gpu_cluster_energy_efficiency.md` added at 14:16, ingested before 14:30. Report 1 (16 docs) does not contain it; report 2 (17 docs) does, but merged it into a broad "Machine learning & NLP" topic; after a prompt fix (distinct subjects get their own topic), report 4 lists "GPU cluster energy efficiency" as its own topic with an L2 quote. All 4 reports remain. |
| Report and navigation | topics, descriptions, coverage, document/L2 links; open from L0; reports not analysed | each report: status, run/workflow id, snapshot size, harness counters, summary, topics with document ids/paths and L2 quotes (fragment id + lines), not-covered list, coverage table. `automation.cli open-latest`: L0 `reports.latest` -> `doc-7ff3c70832` (kind=report, also in ES `lab4-l0`) -> L1 sections -> L2 fragment `#f001` (`traces/open_latest.txt`). Every run's scope excludes `data/_reports/` (16, 17, 17, 17 documents). |
| Failure and limit | bounded retries; omissions -> not complete; retried publication -> no duplicate | run 14:45 with `faults.json`: topics budget 4 model calls -> harness paused -> report labelled PARTIAL - budget: model calls 4/4 used, documents listed as not assigned; `publish_report` attempt 1 failed after writing the file (injected), attempt 2 found the file unchanged and registered it once (`publish_report` attempts 1->2, one file, one catalog entry). |

### Counters

| Task | Temporal | Harness | Model calls | Tokens |
|---|---|---|---|---|
| batch `b7a42113dd6` (14 files) | `ingest_batch` attempts 2 (heartbeat timeout) | 2 runs | 22 | 406,521 |
| batch `b0e7bd1276f` (2 files) | 2 workflow runs (see problems) | 2 runs | 12 | 113,949 |
| batch `bf88eb1e9f9` (1 file) | 1 | 1 run | 11 | 83,269 |
| report 14:15 | all activities attempt 1 | 1 run | 9 | 116,152 |
| report 14:30 | attempt 1 | 1 run | 9 | 104,244 |
| report 14:45 (faults) | `publish_report` attempts 2 | 1 run, paused on budget | 4 | 29,649 |
| report 15:00 | attempt 1 | 1 run | 9 | 122,804 |

Every model call was window-checked (estimate + margin <= admissible input) and every tool result
stayed within its cap (verify, "Harness limits"). Total about 0.98M tokens.

**Re-run from a clean copy (2026-12-04).** `uv` install, `docker compose` with empty volumes, `pytest`
1 passed, then `scripts/demo_lab4.md` steps 1-9 and 12 with a 5-minute schedule: the corpus was ingested
automatically, the duplicate event was rejected, the worker was killed after 7 agent calls and the
activity resumed on attempt 2, both arrivals were ingested, and 2 scheduled reports reached L0 (the
second with the GPU-energy topic); `verify_lab4.py` 27 PASS / 0 FAIL.

### Problems found in the real run and fixed

| Observed | Fix |
|---|---|
| second agent activity in the same worker failed: `RuntimeError: Event loop is closed` (langchain_openai caches its async HTTP client per process; each activity used a new `asyncio.run`) | one long-lived agent event loop per worker (`_agent_loop`); the scripted test could not show it (no HTTP) |
| that failure returned normally, so the workflow completed with a partial batch and could not be restarted | a failed harness run raises (Temporal retries, the retry resumes the harness task); an incomplete batch fails its workflow; the detector restarts batches recorded as partial - batch `b0e7bd1276f` was recovered this way by a detector restart |
| the new-topic file's batch id equalled the test run's (same content) and the event was rejected as a duplicate of the test workflow in the shared namespace | workflow ids include a workspace tag (`ingest-<sha(root)>-<batch>`); the two batches started before the fix keep their old ids |
| report links were workspace-relative (broken when the Markdown is opened from `data/_reports/`) | links relative to the report (`../storage/...`); report 1 still has the old form |
| report 2 put the GPU-energy document into "ML & NLP" | topic prompt: a document with a different subject gets its own topic; report 4 shows the separate topic |
| Temporal container health check failed (`localhost` resolved to IPv6) | health check uses `127.0.0.1:7233` |

## 10. Traces and outputs

| Path | Content |
|---|---|
| `traces/verify.txt` | all checks |
| `traces/detector*.log`, `traces/worker.run*.log` | detector decisions (batches, duplicates, restarts), worker processes (run 1 killed, run 2 retried the activity) |
| `traces/replay_event_during_run.log`, `worker_crash_state.txt`, `worker_restart_retry.txt` | duplicate event, state at the crash, attempt 2 + harness run 2 |
| `traces/ingest-b7a42113dd6.history.json`, `.attempts.txt`, `traces/topic-report-run3.history.json` | Temporal event histories with activity attempts and last failures |
| `traces/arrival_*.log`, `new_topic_write.log` | slow / temp-file writes |
| `traces/schedule_created.json`, `schedule_overlap_skip.json`, `schedule_final.json` | Schedule spec, overlap skip, final state (paused) |
| `traces/faults_run3.json` | the injected faults of the 14:45 run |
| `traces/auto-ingest-*/`, `traces/topics-*/` | harness traces of every agent activity (window checks, model calls, tool calls, compactions) |
| `traces/open_latest.txt`, `traces/status.json` | L0 -> L1 -> L2 of the latest report; batches, files, reports, workflows |
| `outputs/reports/`, `outputs/levels/l0.json`, `outputs/levels/reports.json`, `outputs/catalog.json` | copies of the 4 reports and of the L0 entries / history pointing to them (`workspace/` itself is git-ignored) |
| `workspace/data/_reports/` | the 4 reports (live) |
| `workspace/levels/l0.json`, `levels/reports.json`, `catalog.json`, `.harness/automation.db` | L0 with `reports` block, history + latest, catalog, automation state |

Temporal histories are also visible in the Web UI (<http://localhost:8233>) while the containers keep
their volume.

## 11. Limitations

* The detector is polling (5 s), not OS file events; a file must be unchanged for 2 scans. Files
  replaced or deleted after indexing are not handled (not required).
* One batch per scan: files that become complete in the same scan are ingested by one agent task.
  Concurrency is limited to 2 activities per worker (one ingestion + one report).
* Activity cancellation (graceful worker shutdown) pauses the harness task; a hard kill relies on
  the heartbeat timeout (60 s) and the harness checkpoint - the model call in flight at the crash is
  repeated (it is charged again: the budget counts it twice, it is never reset).
* Topic quality depends on the model: report 2 merged a distinct subject into a broad topic (fixed by a
  prompt rule, visible in report 4). Topic evidence is checked to be verbatim L2 text, not checked for
  being representative.
* The Temporal dev server (`temporal server start-dev`) with SQLite persistence is a local single-node
  Service; production would use a Temporal cluster with Postgres/Cassandra.
* The two first batches carry workflow ids from before the workspace-tag fix (`ingest-<batch>`).
* The worker and the detector run on the host (venv), not in Docker.
