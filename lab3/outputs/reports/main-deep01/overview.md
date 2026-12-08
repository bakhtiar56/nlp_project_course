# Overview — main-deep01

**Goal:** Investigate all checkpoint approaches described in this corpus. For each approach, identify: (1) the checkpoint method or framework name, (2) how it works (coordinated vs uncoordinated, incremental vs full, storage backend, frequency), (3) its stated limitations or known issues, and (4) any error codes or failure modes associated with it. Compare the approaches and their limitations. Cite all evidence with document_id, fragment_id, and line numbers. Focus on documents in the data/checkpointing/ folder and any other documents mentioning checkpoints, snapshots, Tern, Marlin, Kestrel KV, Chandy-Lamport, distributed snapshots, or stream checkpoint comparison.

## Answer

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
