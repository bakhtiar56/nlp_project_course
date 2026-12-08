#!/usr/bin/env bash
# Reproduce all recorded sessions + checks + exports (needs ES running and .env).
set -x
cd "$(dirname "$0")/.."
PY=${PYTHON:-.venv/Scripts/python}
mkdir -p traces
$PY scripts/reset_workspace.py
$PY -u -m organizer.cli --script demo/demo_main.txt --session-name 01-main > traces/01-main.console.txt 2>&1
$PY scripts/verify_lab.py --expect-new-arrivals > traces/01-main.verify.txt 2>&1
ES_URL=http://127.0.0.1:9 $PY -u -m organizer.cli --script demo/demo_es_down.txt --session-name 02-es-down > traces/02-es-down.console.txt 2>&1
$PY -u -m organizer.cli --script demo/demo_retry.txt --session-name 03-retry > traces/03-retry.console.txt 2>&1
MCP_ES_COMMAND=no-such-mcp-server-binary $PY -u -m organizer.cli --script demo/demo_no_mcp.txt --session-name 04-no-mcp > traces/04-no-mcp.console.txt 2>&1
$PY scripts/verify_lab.py --expect-new-arrivals > traces/99-final.verify.txt 2>&1
$PY scripts/export_index.py
cat traces/01-main.verify.txt traces/99-final.verify.txt
