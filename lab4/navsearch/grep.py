"""grep on L1 and L2 - literal (default) or regex matching, not ranked retrieval.

  L2: scans the ORIGINAL source files of every document in scope, line by line, in path order;
      each match -> document_id, path, line, page and the L2 fragment that contains the line.
  L1: scans the rendered L1 records (title / description / summary / keywords / section titles
      and summaries) -> document_id and the matching L1 location.
Results are deterministic and complete; paging (offset cursor) bounds one response only.
"""
from __future__ import annotations

import re

from organizer.workspace import ToolError

from .levels import Levels, page_at, page_starts


def _matcher(pattern: str, regex: bool, case_sensitive: bool):
    if not pattern:
        raise ToolError("INVALID_PATTERN", "pattern must be non-empty")
    flags = 0 if case_sensitive else re.IGNORECASE
    try:
        rx = re.compile(pattern if regex else re.escape(pattern), flags)
    except re.error as exc:
        raise ToolError("INVALID_PATTERN", f"bad regex: {exc}") from exc
    return rx


def grep_l2(levels: Levels, docs: list[dict], pattern: str, regex=False, case_sensitive=False) -> list[dict]:
    rx = _matcher(pattern, regex, case_sensitive)
    out = []
    for d in docs:
        entry = levels.doc_entry(d["document_id"])
        lines = levels.source_lines(entry)
        frags = levels.load_fragments(d["document_id"])
        starts = page_starts(lines)
        for i, ln in enumerate(lines, 1):
            if rx.search(ln):
                frag = next((f["fragment_id"] for f in frags if f["start_line"] <= i <= f["end_line"]), None)
                out.append({"document_id": d["document_id"], "path": d["path"], "line": i,
                            "page": page_at(starts, i), "fragment_id": frag, "text": ln.strip()[:300]})
    return out


def grep_l1(levels: Levels, docs: list[dict], pattern: str, regex=False, case_sensitive=False) -> list[dict]:
    rx = _matcher(pattern, regex, case_sensitive)
    out = []
    for d in docs:
        l1 = levels.load_l1(d["document_id"])
        if not l1:
            continue
        for loc, text in levels.render_l1_lines(l1):
            if rx.search(text):
                out.append({"document_id": d["document_id"], "path": d["path"], "l1_location": loc,
                            "text": text[:300]})
    return out
