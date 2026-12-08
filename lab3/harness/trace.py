"""Run traces: traces/<task_id>/run<N>-<timestamp>.jsonl (+ a readable .md written at run end).

Never contains secrets: settings are logged without the API key, and tool arguments/results are
logged as bounded previews.
"""
from __future__ import annotations

import json
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

PREVIEW = 600


def preview(value, n: int = PREVIEW) -> str:
    s = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + f"…[+{len(s) - n} chars]"


class RunTracer:
    def __init__(self, traces_dir: Path, task_id: str, run_no: int, label: str = "run"):
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        self.dir = Path(traces_dir) / task_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.jsonl = self.dir / f"{label}{run_no:02d}-{stamp}.jsonl"
        self.md = self.jsonl.with_suffix(".md")
        self._lock = threading.Lock()
        self._t0 = time.monotonic()
        self.lines: list[str] = []

    def log(self, event: str, **data):
        rec = {"ts": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
               "t": round(time.monotonic() - self._t0, 3), "event": event, **data}
        line = json.dumps(rec, ensure_ascii=False, default=str)
        with self._lock:
            with open(self.jsonl, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")

    def note(self, text: str):
        """A line for the human-readable markdown trace."""
        with self._lock:
            self.lines.append(text)

    def write_md(self, header: str):
        with self._lock:
            self.md.write_text(header + "\n\n" + "\n".join(self.lines) + "\n", encoding="utf-8")
