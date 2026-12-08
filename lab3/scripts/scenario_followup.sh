#!/usr/bin/env bash
# Scenario 3 - follow-up turns in the same "main" session (after scenario_search.sh):
#   * a completeness request in natural language -> the main agent must choose the EXHAUSTIVE subagent
#   * user interaction while it runs (L1 grep control match + navigation)
#   * resume of the deep subtask that stopped in scenario 2 (main-deep01) in a new process
set -euo pipefail
PY=.venv/Scripts/python; [ -x "$PY" ] || PY=.venv/bin/python
export PYTHONIOENCODING=utf-8
ASK() { echo; echo ">>> $1"; $PY -m navsearch.cli ask --session main "$1"; }
wait_task() { while $PY -m navsearch.cli tasks | grep -E "^$1 " | grep -qE " (queued|running) "; do sleep 10; done; }
{
ASK "Check every document in the storage folder - nothing may be missed - and list every limitation or drawback it mentions, with sources and coverage."
EXH=$($PY -m navsearch.cli tasks | awk '$1 ~ /^main-exha/ {print $1}' | tail -1)
ASK "While that runs: which document's L1 summary or structure mentions RFC-0042? Use grep on L1, then open that document's structure and the L2 text of its motivation section."
wait_task "$EXH"
ASK "The storage check has finished. Give me its findings grouped by document, the coverage, and any limitation that the earlier deep search had missed."
# the deep subtask that stopped without a result in scenario 2 is resumed in a new process
$PY -m navsearch.cli limits main-deep01 --set max_model_calls=60 --set max_tool_calls=300 --set max_total_tokens=1500000 > /dev/null   # in case it stopped on its budget
$PY -m navsearch.cli resume main-deep01 > traces/main-deep01.resume.log 2>&1 || true
$PY -m navsearch.cli status main-deep01
ASK "Subtask main-deep01 was resumed; summarize its final result with sources."
} 2>&1 | tee traces/scenario_followup.log
