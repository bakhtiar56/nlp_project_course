"""Selective reading of large documents: outline, page ranges, line ranges and full-text search.

Every result carries document_id (from the Lab 1 catalog), content_hash and the exact
page/line location, and every read range is recorded in the task store (coverage).
Page markers: a line `<!-- page: N -->` (also accepted: `=== Page N ===` or a form feed).
"""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Optional

from langchain_core.tools import tool

from organizer.tools import _err, _guard, _ok
from organizer.workspace import ToolError, file_hash, read_text_utf8

from .context import CURRENT_RESULT_CAP, HarnessContext
from .tokens import estimate_text, truncate_to_tokens

PAGE_RX = re.compile(r"^\s*(?:<!--\s*page[:\s]+(\d+)\s*-->|=+\s*page\s+(\d+)\s*=+)\s*$", re.I)
MAX_PAGES_PER_READ = 3
MAX_LINES_PER_READ = 150
MAX_CHARS_PER_READ = 9_000
READ_ENVELOPE_TOKENS = 350   # JSON fields around the text
MAX_SEARCH_HITS = 40
MAX_HEADINGS = 60


@lru_cache(maxsize=64)
def _index(path_str: str, mtime_ns: int, size: int):
    """(lines, page_of_line[list], page_starts{page: first_line}) cached by file identity."""
    text = Path(path_str).read_bytes().decode("utf-8")
    lines = text.splitlines()
    page_of_line, starts, page = [], {}, None
    for i, line in enumerate(lines, start=1):
        m = PAGE_RX.match(line)
        if m or line.startswith("\f"):
            page = int(m.group(1) or m.group(2)) if m else (page or 0) + 1
            starts.setdefault(page, i)
        page_of_line.append(page)
    return lines, page_of_line, starts


def load_index(p: Path):
    st = p.stat()
    return _index(str(p), st.st_mtime_ns, st.st_size)


def page_for_line(p: Path, line: int) -> int | None:
    _, pol, _ = load_index(p)
    return pol[line - 1] if 1 <= line <= len(pol) else None


def _numbered(lines, start, end, max_chars, max_tokens=10**9) -> tuple[str, int, bool]:
    """Numbered lines start..end, stopping early at the char or token budget (never mid-line,
    except a single over-long first line which is cut)."""
    out, used, toks = [], 0, 0
    for i in range(start, end + 1):
        row = f"{i}| {lines[i - 1]}"
        t = estimate_text(row) + 2
        if out and (used + len(row) > max_chars or toks + t > max_tokens):
            return "\n".join(out), i - 1, True
        if not out and t > max_tokens:
            return truncate_to_tokens(row, max_tokens) + " …[line cut]", i, True
        out.append(row)
        used += len(row) + 1
        toks += t
    return "\n".join(out), end, False


def build_doc_tools(ctx: HarnessContext):
    ws, catalog, store, tid = ctx.workspace, ctx.catalog, ctx.store, ctx.task_id

    def _tok_budget() -> int:
        cap = CURRENT_RESULT_CAP.get() or ctx.limits.max_tool_result_tokens
        return max(250, min(cap, ctx.limits.max_tool_result_tokens) - READ_ENVELOPE_TOKENS)

    def _doc(path: str):
        p = ws.resolve(path)
        if not p.exists():
            raise ToolError("NOT_FOUND", f"No such file: {path}")
        if p.is_dir():
            raise ToolError("IS_A_DIRECTORY", f"'{path}' is a directory.")
        read_text_utf8(p)  # raises NOT_UTF8
        entry = catalog.find(ws.rel(p))
        return p, (entry or {}).get("document_id"), file_hash(p)

    def _record(p, doc_id, h, s, e, tool_name):
        lines, pol, _ = load_index(p)
        store.add_range(tid, document_id=doc_id, path=ws.rel(p), content_hash=h, start_line=s, end_line=e,
                        start_page=pol[s - 1] if lines else None, end_page=pol[e - 1] if lines else None,
                        tool=tool_name)

    @tool("doc_outline")
    @_guard
    def doc_outline(path: str, heading_offset: int = 0) -> str:
        """Describe a (possibly very large) document WITHOUT reading it: document_id, content_hash,
        size, line_count, page_count and a page/line map of its headings (paged by heading_offset).
        Use it first, then read_pages / read_lines / search_document to read selectively."""
        p, doc_id, h = _doc(path)
        lines, pol, starts = load_index(p)
        heads = [{"line": i, "page": pol[i - 1], "heading": l.lstrip("#").strip()[:100]}
                 for i, l in enumerate(lines, start=1) if l.startswith("#")]
        off = max(0, int(heading_offset))
        return _ok("doc_outline", path=ws.rel(p), document_id=doc_id, content_hash=h,
                   size_bytes=p.stat().st_size, line_count=len(lines), page_count=len(starts),
                   has_page_markers=bool(starts), headings_total=len(heads),
                   headings=heads[off:off + MAX_HEADINGS],
                   more_headings=max(0, len(heads) - off - MAX_HEADINGS))

    @tool("read_pages")
    @_guard
    def read_pages(path: str, start_page: int, end_page: Optional[int] = None) -> str:
        """Read pages start_page..end_page (max 3 pages, ~9000 chars) of a paged document.
        Lines are prefixed with their 1-based line number ("123| text") for exact citation."""
        p, doc_id, h = _doc(path)
        lines, pol, starts = load_index(p)
        if not starts:
            raise ToolError("NO_PAGES", "Document has no page markers; use read_lines.")
        sp = int(start_page)
        ep = int(end_page) if end_page is not None else sp
        if sp not in starts:
            raise ToolError("INVALID_PAGE", f"Page {sp} does not exist (pages {min(starts)}-{max(starts)}).")
        ep = min(max(ep, sp), sp + MAX_PAGES_PER_READ - 1, max(starts))
        s = starts[sp]
        nxt = [starts[k] for k in starts if k > ep]
        e = (min(nxt) - 1) if nxt else len(lines)
        text, e2, cut = _numbered(lines, s, e, MAX_CHARS_PER_READ, _tok_budget())
        _record(p, doc_id, h, s, e2, "read_pages")
        return _ok("read_pages", path=ws.rel(p), document_id=doc_id, content_hash=h, pages=[sp, pol[e2 - 1]],
                   lines=[s, e2], text=text, cut_at_char_limit=cut,
                   next=(f"read_lines from {e2 + 1}" if cut else
                         (f"read_pages start_page={ep + 1}" if ep < max(starts) else "end of document")))

    @tool("read_lines")
    @_guard
    def read_lines(path: str, start_line: int, end_line: int) -> str:
        """Read lines start_line..end_line (1-based, max 150 lines / ~9000 chars) of a text file,
        with line numbers and the page of the first/last line."""
        p, doc_id, h = _doc(path)
        lines, pol, _ = load_index(p)
        if not lines:
            return _ok("read_lines", path=ws.rel(p), document_id=doc_id, text="", note="File is empty.")
        s = max(1, int(start_line))
        if s > len(lines):
            raise ToolError("INVALID_RANGE", f"start_line {s} > line_count {len(lines)}")
        e = min(int(end_line), len(lines), s + MAX_LINES_PER_READ - 1)
        if e < s:
            raise ToolError("INVALID_RANGE", "end_line must be >= start_line")
        text, e2, cut = _numbered(lines, s, e, MAX_CHARS_PER_READ, _tok_budget())
        _record(p, doc_id, h, s, e2, "read_lines")
        return _ok("read_lines", path=ws.rel(p), document_id=doc_id, content_hash=h, lines=[s, e2],
                   pages=[pol[s - 1], pol[e2 - 1]], line_count=len(lines), text=text,
                   more=e2 < len(lines))

    @tool("search_document")
    @_guard
    def search_document(query: str, path: str = "data", regex: bool = False, all_terms: bool = True,
                        max_hits: int = 20, offset: int = 0) -> str:
        """Full-text search in one file or recursively in a folder (default: data/).
        Plain query: case-insensitive; all_terms=true requires every word on the same line,
        false matches any word. regex=true uses a Python regex. Returns document_id, path, page,
        line and a snippet per hit (paged with offset; max 40), plus hits per document."""
        root = ws.resolve(path)
        if not root.exists():
            raise ToolError("NOT_FOUND", f"No such file or folder: {path}")
        if regex:
            try:
                rxs = [re.compile(query, re.I)]
            except re.error as e:
                raise ToolError("INVALID_PATTERN", str(e))
        else:
            terms = [t for t in re.split(r"\s+", query.strip()) if t]
            if not terms:
                raise ToolError("INVALID_PATTERN", "empty query")
            rxs = [re.compile(re.escape(t), re.I) for t in terms] if all_terms else \
                [re.compile("|".join(re.escape(t) for t in terms), re.I)]
        files = [root] if root.is_file() else sorted(f for f in root.rglob("*") if f.is_file())
        limit = max(1, min(int(max_hits), MAX_SEARCH_HITS))
        off = max(0, int(offset))
        hits, total, per_doc = [], 0, {}
        for f in files:
            if not f.resolve().is_relative_to(ws.root):
                continue  # symlink/junction leading outside the task root
            rel = ws.rel(f)
            if rel.split("/", 1)[0] in ws.PROTECTED_DIRS:
                continue
            try:
                lines, pol, _ = load_index(f)
            except (UnicodeDecodeError, OSError):
                continue
            entry = None
            for i, line in enumerate(lines, start=1):
                if all(r.search(line) for r in rxs):
                    total += 1
                    per_doc[rel] = per_doc.get(rel, 0) + 1
                    if off < total <= off + limit:
                        entry = entry or catalog.find(rel) or {}
                        hits.append({"path": rel, "document_id": entry.get("document_id"), "page": pol[i - 1],
                                     "line": i, "snippet": line.strip()[:240]})
        return _ok("search_document", query=query, scope=ws.rel(root), total_hits=total, offset=off,
                   hits=hits, more=max(0, total - off - len(hits)), hits_per_document=per_doc)

    return [doc_outline, read_pages, read_lines, search_document]


__all__ = ["build_doc_tools", "page_for_line", "load_index", "_err"]
