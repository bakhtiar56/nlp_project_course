#!/usr/bin/env bash
# Scenario 2 - main agent, six search combinations, deep + exhaustive delegation (non-blocking),
# partial/resume. Each `ask` is a separate process; history lives in the checkpointer (session "main").
set -euo pipefail
PY=.venv/Scripts/python; [ -x "$PY" ] || PY=.venv/bin/python
export PYTHONIOENCODING=utf-8
ASK() { echo; echo ">>> $1"; $PY -m navsearch.cli ask --session main "$1"; }
wait_task() {   # wait until a subtask leaves queued/running
  while $PY -m navsearch.cli tasks | grep -E "^$1 " | grep -qE " (queued|running) "; do sleep 10; done; }

{
# simple questions answered directly + follow-up using conversation context
ASK "What does error ERR-CKPT-4471 mean?"
ASK "And what should an operator do about it?"
# paraphrase (no shared keywords) and an unanswerable question
ASK "Do confirmed writes persist if the machine unexpectedly shuts down?"
ASK "Under which license is Kestrel KV released?"
# search confirmation for a document that arrived through the new-files CLI ingestion
ASK "What caused the outage with error ERR-CKPT-5120?"
# explicit demonstration of the six method/level combinations
ASK "For a demo of the search tools: find what the corpus says about hybrid search and RFC-0042 using full-text, grep and vector search, each on L1 and on L2, then open the best L2 fragment and answer with citations."

# deep search, non-blocking: launch, talk about something else, then collect the result
ASK "Investigate checkpoint approaches in this corpus, compare their limitations and cite evidence."
DEEP=$($PY -m navsearch.cli tasks | awk '$1 ~ /^main-deep/ {print $1}' | tail -1)
ASK "While that runs: what happens when the leader of a Raft cluster disappears?"
ASK "Is the checkpoint investigation finished yet?"
wait_task "$DEEP"
ASK "Summarize the result of the checkpoint investigation with its sources."

# exhaustive search, non-blocking
ASK "Read every storage document and list all limitations with sources."
EXH=$($PY -m navsearch.cli tasks | awk '$1 ~ /^main-exha/ {print $1}' | tail -1)
ASK "Meanwhile, what does Project Heron use to persist agent state, and what happens if a worker crashes mid-step?"
wait_task "$EXH"
ASK "Give me the complete list of storage limitations from the exhaustive search, with sources and coverage."
} 2>&1 | tee traces/scenario_search.log

# partial + resume: a small model-call budget stops the exhaustive scan with a partial result
{
$PY -m navsearch.cli delegate --parent main --kind exhaustive --folder storage --set max_model_calls=6 \
    --assignment "Check every document in the storage folder and list every limitation or drawback it mentions, with sources."
P=$($PY -m navsearch.cli tasks | awk '$1 ~ /^main-exha/ {print $1}' | tail -1)
wait_task "$P"
$PY -m navsearch.cli status "$P"
$PY -m navsearch.cli limits "$P" --set max_model_calls=70
$PY -m navsearch.cli resume "$P"
$PY -m navsearch.cli status "$P"
ASK "What did subtask $P find, and is its coverage complete?"
} 2>&1 | tee traces/scenario_partial_resume.log
