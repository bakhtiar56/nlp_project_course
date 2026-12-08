#!/usr/bin/env bash
# Scenario 1 - agentic ingestion reusing Labs 1-2 (run from lab3/; needs .env, Elasticsearch, venv).
#   1. fresh workspace with the 44-file input corpus
#   2. ingestion agent (Lab 1 organizer + Lab 2 harness); paused FROM ANOTHER PROCESS after 12 L1
#      records, then resumed in a new process (progress + spending kept)
#   3. repeated ingestion of the same (now empty) folder -> nothing duplicated
#   4. freeze fixtures/MANIFEST.json
#   5. new files: copy fixtures/corpus/new_files into workspace/new_files and run the SEPARATE CLI
#      ingestion with that folder parameter; old corpus stays, no duplicates
set -euo pipefail
PY=.venv/Scripts/python; [ -x "$PY" ] || PY=.venv/bin/python
export PYTHONIOENCODING=utf-8
GOAL="Use topic folders by technical subject: storage (storage engines, logs, file formats), checkpointing (checkpoints, snapshots, recovery), search (information retrieval, indexing, Elasticsearch), distributed (consensus, replication, RPC), ml (models, NLP, agents); keep projects, meetings and instructions folders for project documents, meeting notes and how-to guides."
mkdir -p traces

$PY -m navsearch.cli prepare --fresh
$PY -m navsearch.cli ingest --folder input --task-id ingest-initial --goal "$GOAL" > traces/ingest-initial.run1.log 2>&1 &
ING=$!
until [ "$(ls workspace/levels/l1 2>/dev/null | grep -c json)" -ge 12 ]; do sleep 15; done
$PY -m navsearch.cli pause ingest-initial          # cross-process pause
wait $ING || true
$PY -m navsearch.cli status ingest-initial
$PY -m navsearch.cli resume ingest-initial > traces/ingest-initial.run2.log 2>&1
$PY -m navsearch.cli levels | tee traces/levels_after_initial.json

# repeated ingestion: the completed task is re-run on the same folder -> no new records
$PY -m navsearch.cli ingest --folder input --task-id ingest-initial > traces/ingest-initial.rerun.log 2>&1
$PY -m navsearch.cli levels | tee traces/levels_after_rerun.json
$PY -m navsearch.cli manifest

# new-file batch through the separate CLI invocation with its folder parameter
mkdir -p workspace/new_files && cp fixtures/corpus/new_files/* workspace/new_files/
$PY -m navsearch.cli ingest --folder new_files --task-id ingest-new-files > traces/ingest-new-files.log 2>&1
$PY -m navsearch.cli levels | tee traces/levels_after_new_files.json
