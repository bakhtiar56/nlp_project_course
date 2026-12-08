# Lab 4 demo procedure (reproduces the recorded run)

All commands from `lab4/` with the venv (`PY=.venv/Scripts/python`; Linux/macOS `.venv/bin/python`).
Long-running processes go in separate terminals. Times are those of the recorded run (UTC).

| # | Action | Command | Expected / recorded evidence |
|---|---|---|---|
| 0 | services + clean workspace | `docker compose up -d` ; `$PY -m automation.cli prepare --fresh` | `lab4-temporal`, `lab4-es` healthy; indices `lab4-l0/l1/l2` created |
| 1 | worker, detector | `$PY -m automation.cli worker` ; `$PY -m automation.cli detector` | `traces/worker.run1.log`, `traces/detector.log` |
| 2 | corpus arrives | `cp fixtures/initial/* workspace/input/` | after 2 stable scans: batch `b7a42113dd6` (14 files) -> `inbox/`, workflow started |
| 3 | duplicate event while running | `$PY -m automation.cli replay-event b7a42113dd6` | `duplicate` (Temporal rejects the id) - `traces/replay_event_during_run.log` |
| 4 | worker crash during the agent activity | wait until the harness task has >= 5 model calls, then kill the worker process (`taskkill /F /PID <workspace/automation/worker.pid>`), start the worker again | Temporal: `ingest_batch` attempt 2 after `activity Heartbeat timeout`; harness `auto-ingest-b7a42113dd6` run 2 restored 26 checkpointed messages with 6 calls already counted (`traces/worker_crash_state.txt`, `worker_restart_retry.txt`, `ingest-b7a42113dd6.attempts.txt`) |
| 5 | two files added during execution | `$PY scripts/slow_write.py fixtures/arrivals/lecture07_query_processing.md workspace/input --seconds 20` and `$PY scripts/slow_write.py fixtures/arrivals/checkpoint_postmortem_2026-11.md workspace/input --seconds 16 --tmp-rename` | detector waits for both writes to finish, batch `b0e7bd1276f` |
| 6 | Schedule | `$PY -m automation.cli schedule create --every 15m` | runs at :00/:15/:30/:45, overlap SKIP |
| 7 | report 1 | (scheduled 14:15) | `data/_reports/topics_topic-report-2026-12-04-141500Z.md`, L0 latest |
| 8 | new-topic file | `$PY scripts/slow_write.py fixtures/new_topic/gpu_cluster_energy_efficiency.md workspace/input --seconds 8 --tmp-rename` | ingested automatically before 14:30 |
| 9 | report 2 + overlap | (scheduled 14:30) ; right after it starts: `$PY -m automation.cli schedule trigger` | report 2 covers the new document; the triggered action is skipped (`skipped_overlap: 1`, `traces/schedule_overlap_skip.json`) |
| 10 | failure + budget limit | before 14:45 write `workspace/automation/faults.json` = `{"topics_limits": {"max_model_calls": 4}, "publish_report": {"fail_after_write_attempts": 1}}`; remove it after the run | report 3 labelled PARTIAL (budget), `publish_report` attempt 1 fails after writing the file, attempt 2 registers the same file - one report |
| 11 | clean run | (scheduled 15:00) | report 4 complete |
| 12 | open from L0 / check | `$PY -m automation.cli open-latest` ; `$PY -m automation.cli status` ; `$PY scripts/verify_lab4.py` | `traces/open_latest.txt`, `traces/status.json`, `traces/verify.txt` |
| 13 | stop | `$PY -m automation.cli schedule pause` (or `delete`) ; stop worker/detector ; `docker compose down` | |
