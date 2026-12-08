"""Run one process-run of a task with the scripted model (used by the restart/cancel tests).

    python tests/run_fake_task.py ROOT TASK_ID TOTAL_STEPS [DELAY_S]
"""
from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import harness.agent as agent_mod  # noqa: E402
from fake_llm import factory  # noqa: E402
from harness.runner import run_task  # noqa: E402
from organizer.config import load_settings  # noqa: E402


def main():
    root, task_id, steps = Path(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    delay = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0
    agent_mod.MODEL_FACTORY = factory(root / ".harness" / "state.db", task_id, total_steps=steps, delay_s=delay)
    res = asyncio.run(run_task(root=root, task_id=task_id, settings=load_settings(), traces_dir=root / "traces",
                               use_mcp=False, quiet=True))
    print(json.dumps(res))


if __name__ == "__main__":
    main()
