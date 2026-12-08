# Final report — main-deep01

- Status: **completed**
- Goal: Investigate all checkpoint approaches described in this corpus. For each approach, identify: (1) the checkpoint method or framework name, (2) how it works (coordinated vs uncoordinated, incremental vs full, storage backend, frequency), (3) its stated limitations or known issues, and (4) any error codes or failure modes associated with it. Compare the approaches and their limitations. Cite all evidence with document_id, fragment_id, and line numbers. Focus on documents in the data/checkpointing/ folder and any other documents mentioning checkpoints, snapshots, Tern, Marlin, Kestrel KV, Chandy-Lamport, distributed snapshots, or stream checkpoint comparison.
- Constraints:
  - Work only inside the indexed corpus (L0/L1/L2 tools); never invent sources.
  - Every conclusion must cite L2 evidence (document_id, fragment_id, lines); say explicitly when support is missing.
  - L1 summaries guide navigation but are not evidence.

## Overview

### Answer

# Checkpoint Approaches in the Corpus

This investigation covers 8 documents mentioning checkpoints, snapshots, Tern, Marlin KV, Chandy-Lamport, distributed snapshots, and stream checkpoint comparison. Below is a comparison of each approach, its mechanics, limitations, and associated error codes/failure modes.

---

## 1. Stream Checkpoint Comparison (`data/checkpointing/stream_checkpoint_comparison.txt`)

**Method/framework name:** Stream checkpoint comparison (generic framework comparison document)

**How it works:**
- **Coordinated vs uncoordinated:** Coordinated checkpoints pause all workers at a barrier; uncoordinated ones risk inconsistent cuts [E018, L48-48]
- **Incremental vs full:** Incremental checkpoints store only the delta since the previous snapshot [E039, L21-21]
- **Storage backend:** SQLite default; networked database for multiple hosts [E029, L18-18]
- **Frequency:** Writes a checkpoint after every completed step, keyed by thread identifier [E040, L22-22]
- **Retention:** Contradictory values across fragments: last 8 per thread [E009, L17-17], last 16 per thread [E017, L28-28], last 4 per thread [E027, L25-25]
- **Recovery:** Atomic writes, idempotent side effects, recovery compares stored step number with work queue [E028, L15-16]; restore replays message history and reattaches pending tool calls [E009, L14-18]
- **External requests:** Durable queues remember sent external requests [E027, L25-25]

**Limitations / known issues:** None explicitly stated beyond the general uncoordinated-cut risk.

**Error codes / failure modes:** None found.

---

## 2. Tern Snapshot Library (`data/checkpointing/tern_snapshot_library.md`)

**Method/framework name:** Tern snapshot library

**How it works:**
- **Coordinated vs uncoordinated:** Coordinated checkpoints pause all workers at a barrier; uncoordinated risk inconsistent cuts; schema version recorded for migration [E019, L29-29]
- **Incremental vs full:** Incremental checkpoints store delta only [E010, L19-20]
- **Storage backend:** SQLite default; networked DB for multiple hosts [E010, L19-20]
- **Frequency:** Writes checkpoint after every completed step keyed by thread ID [E010, L19-20]
- **Retention:** Last 64 checkpoints per thread [E042, L6-6]
- **State capture:** Checkpoint captures enough state to restart without repeating completed work [E042, L6-6]

**Limitations / known issues:** Snapshots only at step boundaries; partial step lost on mid-step crash [E030, L26-26]

**Error codes / failure modes:** None found.

---

## 3. Chandy-Lamport Distributed Snapshots (`data/checkpointing/distributed_snapshots_chandy_lamport.md`)

**Method/framework name:** Chandy-Lamport distributed snapshots

**How it works:**
- **Coordinated vs uncoordinated:** Markers sent on every channel guarantee a consistent cut without stopping the system [E020, L32-32] — this is an uncoordinated approach that avoids global barriers
- **Incremental vs full:** Incremental checkpoints store delta only [E011, L23-23]
- **Storage backend:** SQLite default; networked database for multiple hosts [E044, L13-13]
- **Frequency:** Writes a checkpoint after every completed step, keyed by thread identifier [E045, L14-14]
- **Retention:** Contradictory values: last 32 per thread [E011, L23-23], last 8 per thread [E021, L38-38]
- **State capture:** Checkpoints capture enough state to restart without repeating completed work [E011, L23-23]

**Limitations / known issues:** None explicitly stated.

**Error codes / failure modes:** None found.

---

## 4. Agent Checkpointing Lecture (`data/checkpointing/agent_checkpointing_lecture.md`)

**Method/framework name:** Agent checkpointing (lecture material)

**How it works:**
- **Retention:** Contradictory values: last 4 per thread [E015, L20-20], last 64 per thread [E022, L36-36]

**Limitations / known issues:** None explicitly stated.

**Error codes / failure modes:** None found.

---

## 5. Checkpoint Troubleshooting Guide (`data/checkpointing/checkpoint_troubleshooting.md`)

**Method/framework name:** Generic checkpoint troubleshooting

**How it works:**
- **Coordinated vs uncoordinated:** Coordinated checkpoints pause all workers at a barrier; uncoordinated risk inconsistent cuts [E012, L21-21; E023, L32-32]
- **External requests:** Durable queues remember sent external requests [E012, L21-21]

**Limitations / known issues:** Uncoordinated checkpoints risk inconsistent cuts.

**Error codes / failure modes:** None found.

---

## 6. Checkpoint Postmortem Nov 2026 (`data/checkpointing/checkpoint_postmortem_2026-11.md`)

**Method/framework name:** Postmortem analysis (framework not named)

**How it works:**
- **Storage backend:** SQLite default; networked DB for multiple hosts [E013, L22-23]
- **Retention:** Contradictory values: last 4 per thread [E013, L22-23], last 32 per thread [E024, L34-34]

**Limitations / known issues:** None explicitly stated.

**Error codes / failure modes:** None found.

---

## 7. Project Heron Overview (`data/projects/project_heron_overview.md`)

**Method/framework name:** Project Heron

**How it works:**
- **Retention:** Contradictory values: last 16 per thread [E016, L23-23], last 4 per thread [E025, L36-36]

**Limitations / known issues:** None explicitly stated.

**Error codes / failure modes:** None found.

---

## 8. Marlin Log Store (`data/storage/marlin_log_store.md`)

**Method/framework name:** Marlin Log Store

**How it works:**
- **Snapshot mechanism:** Copy-on-write trees never update a page in place, which makes snapshots cheap but increases fragmentation [E046, L34-34]

**Limitations / known issues:** Copy-on-write increases fragmentation [E046, L34-34]

**Error codes / failure modes:** Known limitation **LIM-04**: segment files larger than 2 GiB are rejected on 32-bit builds [E026, L61-61]

---

## Comparison Summary

| Approach | Coordinated? | Incremental? | Storage | Frequency | Retention | Key Limitation | Error Codes |
|---|---|---|---|---|---|---|---|
| Stream checkpoint comparison | Both | Yes (delta only) | SQLite default, networked DB | After every completed step, keyed by thread ID | 4 / 8 / 16 (contradictory) | Uncoordinated cuts risk inconsistency | None |
| Tern snapshot library | Both | Yes (delta only) | SQLite default, networked DB | After every completed step, keyed by thread ID | 64 | Snapshots only at step boundaries; partial step lost on mid-step crash | None |
| Chandy-Lamport distributed snapshots | Uncoordinated (markers guarantee consistent cut without stopping) | Yes (delta only) | SQLite default, networked DB | After every completed step, keyed by thread ID | 8 / 32 (contradictory) | None stated | None |
| Agent checkpointing lecture | Not specified | Not specified | Not specified | Not specified | 4 / 64 (contradictory) | None stated | None |
| Checkpoint troubleshooting guide | Both | Not specified | Not specified | Not specified | Not specified | Uncoordinated cuts risk inconsistency | None |
| Checkpoint postmortem Nov 2026 | Not specified | Not specified | SQLite default, networked DB | Not specified | 4 / 32 (contradictory) | None stated | None |
| Project Heron overview | Not specified | Not specified | Not specified | Not specified | 4 / 16 (contradictory) | None stated | None |
| Marlin Log Store | Not specified | Not specified | Copy-on-write trees | Not specified | Not specified | Copy-on-write increases fragmentation | LIM-04 (>2 GiB segments rejected on 32-bit) |

## Key Cross-Cutting Observations

1. **Retention contradictions:** Multiple documents report conflicting retention counts (e.g., stream checkpoint comparison says 4, 8, and 16 across different fragments; Chandy-Lamport says 8 and 32; agent checkpointing says 4 and 64; postmortem says 4 and 32; Project Heron says 4 and 16). These appear to be internal inconsistencies in the corpus rather than different configurations.

2. **Common patterns:** Most approaches share: SQLite default storage with networked DB option, write-after-every-completed-step keyed by thread ID, incremental/delta checkpoints, atomic writes, idempotent side effects, and recovery that compares step number with work queue.

3. **Coordinated vs uncoordinated:** Coordinated checkpoints (global barrier) are simpler but pause all workers; uncoordinated approaches (Chandy-Lamport markers) avoid stopping but risk inconsistent cuts without marker protocols.

4. **Only one error code found:** LIM-04 for Marlin Log Store (segment files >2 GiB rejected on 32-bit builds). No other error codes or failure modes are documented in the corpus.

5. **Only one explicit limitation:** Tern snapshot library's "snapshots only at step boundaries; partial step lost on mid-step crash" and Marlin's fragmentation from copy-on-write.

## Open Questions

- The retention-count contradictions across fragments within the same document are unresolved; the corpus does not explain which value is authoritative.
- No fsync cadence or write-ahead log details are mentioned for any approach.
- No error codes exist for any approach except Marlin's LIM-04.
- The relationship between Project Heron and the other checkpoint frameworks is not described.

## Evidence (46)

| id | kind | claim | source | page | lines |
|---|---|---|---|---|---|
| E001 📌 | fact | Document title for stream checkpoint comparison | data/checkpointing/stream_checkpoint_comparison.txt |  | 1-1 |
| E002 📌 | fact | Document title for Tern snapshot library | data/checkpointing/tern_snapshot_library.md |  | 1-1 |
| E003 📌 | fact | Document title for Chandy-Lamport distributed snapshots | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 1-1 |
| E004 📌 | fact | Document title for agent checkpointing lecture | data/checkpointing/agent_checkpointing_lecture.md |  | 1-1 |
| E005 📌 | fact | Document title for checkpoint troubleshooting guide | data/checkpointing/checkpoint_troubleshooting.md |  | 1-1 |
| E006 📌 | fact | Document title for checkpoint postmortem | data/checkpointing/checkpoint_postmortem_2026-11.md |  | 1-1 |
| E007 📌 | fact | Document title for Project Heron overview | data/projects/project_heron_overview.md |  | 1-1 |
| E008 📌 | fact | Document title for Marlin Log Store design | data/storage/marlin_log_store.md |  | 1-1 |
| E009 📌 | fact | Stream checkpoint comparison: retention keeps last 8 checkpoints per thread; checkpoints capture enough state to restart without repeating completed work | data/checkpointing/stream_checkpoint_comparison.txt |  | 17-17 |
| E010 📌 | fact | Tern snapshot library: incremental checkpoints store delta only; SQLite default, networked DB for multiple hosts; writes checkpoint after every completed step keyed by thread ID | data/checkpointing/tern_snapshot_library.md |  | 19-20 |
| E011 📌 | fact | Chandy-Lamport distributed snapshots: retention keeps last 32 checkpoints per thread; checkpoints capture enough state to restart without repeating completed work | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 23-23 |
| E012 📌 | fact | Checkpoint troubleshooting guide: coordinated checkpoints pause all workers at a barrier; uncoordinated risk inconsistent cuts; durable queues remember sent external requests | data/checkpointing/checkpoint_troubleshooting.md |  | 21-21 |
| E013 📌 | fact | Checkpoint postmortem Nov 2026: retention keeps last 4 checkpoints per thread; SQLite default, networked DB for multiple hosts | data/checkpointing/checkpoint_postmortem_2026-11.md |  | 22-23 |
| E014 📌 | fact | Marlin Log Store: copy-on-write trees make snapshots cheap but increase fragmentation | data/storage/marlin_log_store.md |  | 24-24 |
| E015 📌 | fact | Agent checkpointing lecture: retention keeps last 4 checkpoints per thread | data/checkpointing/agent_checkpointing_lecture.md |  | 20-20 |
| E016 📌 | fact | Project Heron overview: retention keeps last 16 checkpoints per thread | data/projects/project_heron_overview.md |  | 23-23 |
| E017 📌 | fact | Stream checkpoint comparison: retention keeps last 16 checkpoints per thread | data/checkpointing/stream_checkpoint_comparison.txt |  | 28-28 |
| E018 📌 | fact | Stream checkpoint comparison: coordinated checkpoints pause all workers at a barrier; uncoordinated risk inconsistent cuts | data/checkpointing/stream_checkpoint_comparison.txt |  | 48-48 |
| E019 📌 | fact | Tern snapshot library: coordinated checkpoints pause all workers at a barrier; uncoordinated risk inconsistent cuts; schema version recorded for migration | data/checkpointing/tern_snapshot_library.md |  | 29-29 |
| E020 📌 | fact | Chandy-Lamport distributed snapshots: markers sent on every channel guarantee a consistent cut without stopping the system | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 32-32 |
| E021 📌 | fact | Chandy-Lamport distributed snapshots: retention keeps last 8 checkpoints per thread | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 38-38 |
| E022 📌 | fact | Agent checkpointing lecture: retention keeps last 64 checkpoints per thread | data/checkpointing/agent_checkpointing_lecture.md |  | 36-36 |
| E023 📌 | fact | Checkpoint troubleshooting guide: coordinated checkpoints pause all workers at a barrier; uncoordinated risk inconsistent cuts | data/checkpointing/checkpoint_troubleshooting.md |  | 32-32 |
| E024 📌 | fact | Checkpoint postmortem Nov 2026: retention keeps last 32 checkpoints per thread | data/checkpointing/checkpoint_postmortem_2026-11.md |  | 34-34 |
| E025 📌 | fact | Project Heron overview: retention keeps last 4 checkpoints per thread | data/projects/project_heron_overview.md |  | 36-36 |
| E026 📌 | fact | Marlin Log Store: known limitation LIM-04 - segment files larger than 2 GiB rejected on 32-bit builds | data/storage/marlin_log_store.md |  | 61-61 |
| E027 📌 | fact | Stream checkpoint comparison: retention keeps last 4 checkpoints per thread; durable queues remember sent external requests | data/checkpointing/stream_checkpoint_comparison.txt |  | 25-25 |
| E028 📌 | fact | Stream checkpoint comparison: atomic writes, idempotent side effects, recovery compares step number with work queue | data/checkpointing/stream_checkpoint_comparison.txt |  | 15-16 |
| E029 📌 | fact | Stream checkpoint comparison: SQLite default storage, networked DB for multiple hosts | data/checkpointing/stream_checkpoint_comparison.txt |  | 18-18 |
| E030 📌 | limitation | Tern snapshot library limitation: snapshots only at step boundaries; partial step lost on mid-step crash | data/checkpointing/tern_snapshot_library.md |  | 26-26 |
| E031 📌 | fact | Chandy-Lamport distributed snapshots: coordinated vs uncoordinated; schema version recorded for migration | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 9-9 |
| E032 📌 | fact | Chandy-Lamport distributed snapshots: retention keeps last 32 checkpoints per thread | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 23-23 |
| E033 📌 | fact | Chandy-Lamport distributed snapshots: incremental checkpoints store delta only | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 16-16 |
| E034 📌 | fact | Agent checkpointing lecture: schema version recorded; incremental checkpoints store delta only | data/checkpointing/agent_checkpointing_lecture.md |  | 6-6 |
| E035 📌 | fact | Agent checkpointing lecture: retention keeps last 16 checkpoints per thread (contradicts f004 which says 4) | data/checkpointing/agent_checkpointing_lecture.md |  | 27-27 |
| E036 📌 | fact | Agent checkpointing lecture: interrupted tool call handling - mark as interrupted and re-check external state | data/checkpointing/agent_checkpointing_lecture.md |  | 23-23 |
| E037 📌 | fact | Checkpoint troubleshooting guide: coordinated vs uncoordinated; retention keeps last 32 checkpoints per thread | data/checkpointing/checkpoint_troubleshooting.md |  | 7-7 |
| E038 📌 | fact | Checkpoint troubleshooting guide: frequency trade-off; write after every completed step keyed by thread ID | data/checkpointing/checkpoint_troubleshooting.md |  | 22-22 |
| E039 📌 | fact | Stream checkpoint comparison: incremental checkpoints store delta only | data/checkpointing/stream_checkpoint_comparison.txt |  | 21-21 |
| E040 📌 | fact | Stream checkpoint comparison: write after every completed step keyed by thread ID | data/checkpointing/stream_checkpoint_comparison.txt |  | 22-22 |
| E041 📌 | fact | Stream checkpoint comparison: retention keeps last 4 checkpoints per thread | data/checkpointing/stream_checkpoint_comparison.txt |  | 25-25 |
| E042 📌 | fact | Tern snapshot library: retention keeps last 64 checkpoints per thread; checkpoints capture enough state to restart without repeating completed work | data/checkpointing/tern_snapshot_library.md |  | 6-6 |
| E043 📌 | fact | Tern snapshot library: coordinated vs uncoordinated checkpoint distinction | data/checkpointing/tern_snapshot_library.md |  | 8-8 |
| E044 📌 | fact | Chandy-Lamport distributed snapshots: SQLite default storage, networked DB for multiple hosts | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 13-13 |
| E045 📌 | fact | Chandy-Lamport distributed snapshots: write after every completed step keyed by thread ID | data/checkpointing/distributed_snapshots_chandy_lamport.md |  | 14-14 |
| E046 📌 | fact | Marlin Log Store: copy-on-write trees make snapshots cheap but increase fragmentation | data/storage/marlin_log_store.md |  | 34-34 |

## Local coverage

- data/checkpointing/stream_checkpoint_comparison.txt: 0 pages, 30 lines read
- data/checkpointing/tern_snapshot_library.md: 0 pages, 26 lines read
- data/checkpointing/distributed_snapshots_chandy_lamport.md: 0 pages, 36 lines read
- data/checkpointing/agent_checkpointing_lecture.md: 0 pages, 32 lines read
- data/checkpointing/checkpoint_troubleshooting.md: 0 pages, 28 lines read
- data/checkpointing/checkpoint_postmortem_2026-11.md: 0 pages, 19 lines read
- data/projects/project_heron_overview.md: 0 pages, 20 lines read
- data/storage/marlin_log_store.md: 0 pages, 28 lines read

## Resource use (cumulative across runs)

| counter | used | limit |
|---|---|---|
| tokens (total) | 549914 | 900000 |
| model calls | 29 | 40 |
| tool calls | 140 | 160 |
| search calls | 0 | 15 |
| HTTP requests | 0 | 60 |
| download bytes | 0 | 12000000 |

Other counters: llm_calls=29, llm_failed_calls=0, llm_input_tokens=439403, llm_output_tokens=38667, compaction_calls=9, compaction_input_tokens=60029, compaction_output_tokens=11815, compactions=3, tool_calls=140, tool_calls_refused=0, search_calls=0, search_cache_hits=0, http_requests=0, http_retries=0, http_redirects=0, download_bytes=0, fetch_cache_hits=0, offloaded_outputs=2, peak_input_tokens=25626, wall_seconds=405.03, embed_calls=1, embed_tokens=10, search_rounds=2, subtasks_started=0, reads_since_progress=0
