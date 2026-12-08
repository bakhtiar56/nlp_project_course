"""Session traces: machine-readable JSONL plus a human-readable Markdown transcript."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

MAX_RESULT_CHARS = 1500


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _short(s: str, n: int = MAX_RESULT_CHARS) -> str:
    s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False, default=str)
    return s if len(s) <= n else s[:n] + f"... [+{len(s) - n} chars]"


class Tracer:
    def __init__(self, traces_dir: Path, session_name: str | None = None):
        traces_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        base = traces_dir / f"{session_name or 'session'}-{stamp}"
        self.jsonl_path = base.with_suffix(".jsonl")
        self.md_path = base.with_suffix(".md")
        self._jsonl = open(self.jsonl_path, "a", encoding="utf-8")
        self._md = open(self.md_path, "a", encoding="utf-8")

    def event(self, kind: str, **data) -> None:
        rec = {"ts": _now(), "event": kind, **data}
        self._jsonl.write(json.dumps(rec, ensure_ascii=False, default=str) + "\n")
        self._jsonl.flush()

    def md(self, text: str) -> None:
        self._md.write(text + "\n")
        self._md.flush()

    def md_block(self, title: str, body: str, lang: str = "") -> None:
        self.md(f"<details><summary>{title}</summary>\n\n```{lang}\n{_short(body)}\n```\n</details>\n")

    def close(self) -> None:
        self._jsonl.close()
        self._md.close()


__all__ = ["Tracer", "_short"]
