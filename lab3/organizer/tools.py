"""The eight required file tools plus catalog and skill helpers.

Every tool returns a JSON string with a consistent envelope:
    {"ok": true,  "tool": <name>, ...result fields}
    {"ok": false, "tool": <name>, "error": {"code": ..., "message": ...}}
Expected failures (missing file, bad n, conflicts, HTTP errors, timeouts) are
observations the agent can react to; they never raise out of the tool.
"""
from __future__ import annotations

import functools
import json
import re
import shutil
import threading
from pathlib import Path
from typing import Literal, Optional

import httpx
from langchain_core.tools import StructuredTool, tool

from .catalog import Catalog
from .skills import SkillRegistry
from .workspace import ToolError, Workspace, file_hash, read_text_utf8

MAX_READ_CHARS = 20_000
CAT_MAX_CHARS = 40_000     # Lab 2: cat refuses bigger files (no whole-document reads)
MAX_LINES = 300            # Lab 2: large documents are read with read_pages/read_lines
MAX_GREP_MATCHES = 200
MAX_LS_ENTRIES = 500
MAX_WRITE_CHARS = 100_000
WEB_MAX_BYTES = 200_000
WEB_TIMEOUT_S = 10.0


def _ok(tool_name: str, **fields) -> str:
    return json.dumps({"ok": True, "tool": tool_name, **fields}, ensure_ascii=False)


def _err(tool_name: str, code: str, message: str, **details) -> str:
    body = {"code": code, "message": message}
    body.update(details)
    return json.dumps({"ok": False, "tool": tool_name, "error": body}, ensure_ascii=False)


# The prebuilt ToolNode runs the tool calls of one AIMessage in parallel threads. File moves and
# catalog read-modify-write cycles must not interleave, so every tool body runs under one lock.
_TOOL_LOCK = threading.RLock()


def _guard(fn):
    """Serialize execution and turn ToolError / unexpected exceptions into error observations."""
    name = fn.__name__.removeprefix("tool_")

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            with _TOOL_LOCK:
                return fn(*args, **kwargs)
        except ToolError as e:
            return _err(name, e.code, e.message, **e.details)
        except PermissionError as e:
            return _err(name, "PERMISSION_DENIED", str(e))
        except Exception as e:  # noqa: BLE001 - last-resort observation
            return _err(name, "INTERNAL_ERROR", f"{type(e).__name__}: {e}")

    return wrapper


def _positive_n(n) -> int:
    try:
        n_int = int(n)
    except (TypeError, ValueError):
        raise ToolError("INVALID_N", f"n must be a positive integer, got {n!r}.")
    if isinstance(n, float) and n != n_int:
        raise ToolError("INVALID_N", f"n must be a positive integer, got {n!r}.")
    if n_int < 1:
        raise ToolError("INVALID_N", f"n must be a positive integer (>= 1), got {n!r}.")
    return min(n_int, MAX_LINES)


def _existing_file(ws: Workspace, path: str) -> Path:
    p = ws.resolve(path)
    if not p.exists():
        raise ToolError("NOT_FOUND", f"No such file: {path}")
    if p.is_dir():
        raise ToolError("IS_A_DIRECTORY", f"'{path}' is a directory; use ls.")
    return p


def _suggest_free_name(dest: Path) -> Path:
    for i in range(2, 1000):
        cand = dest.with_name(f"{dest.stem}_{i}{dest.suffix}")
        if not cand.exists():
            return cand
    raise ToolError("CONFLICT", "Could not find a free name.")


def build_file_tools(ws: Workspace, catalog: Catalog) -> list[StructuredTool]:
    """The eight required tools: cat, head, tail, grep, ls, write, move, web_fetch."""

    @tool("cat")
    @_guard
    def tool_cat(path: str) -> str:
        """Read a UTF-8 text file inside the workspace.

        Args:
            path: workspace-relative path, e.g. "input/notes.md" or "data/courses/a.md".
        Returns path, text (with no line numbers), line_count and a truncation flag
        (text is cut at 20000 characters)."""
        p = _existing_file(ws, path)
        text = read_text_utf8(p)
        if len(text) > CAT_MAX_CHARS:
            raise ToolError("FILE_TOO_LARGE", f"'{ws.rel(p)}' has {len(text)} characters / {len(text.splitlines())} lines; "
                            "a whole large document must not be read in one call. Use doc_outline, then "
                            "read_pages / read_lines / search_document.")
        truncated = len(text) > MAX_READ_CHARS
        return _ok(
            "cat", path=ws.rel(p), size_bytes=p.stat().st_size, line_count=len(text.splitlines()),
            text=text[:MAX_READ_CHARS], truncated=truncated,
            note="File is empty." if not text else None,
        )

    @tool("head")
    @_guard
    def tool_head(path: str, n: int = 10) -> str:
        """Return the first n lines of a text file (n is a positive integer, max 300).

        Shorter files return all available lines. Each line is returned with its 1-based number."""
        n_int = _positive_n(n)
        p = _existing_file(ws, path)
        lines = read_text_utf8(p).splitlines()
        sel = lines[:n_int]
        return _ok("head", path=ws.rel(p), n=n_int, total_lines=len(lines),
                   lines=[{"line": i + 1, "text": t} for i, t in enumerate(sel)])

    @tool("tail")
    @_guard
    def tool_tail(path: str, n: int = 10) -> str:
        """Return the last n lines of a text file in their original order (n positive, max 300).

        An empty file returns an empty list. Each line is returned with its 1-based number."""
        n_int = _positive_n(n)
        p = _existing_file(ws, path)
        lines = read_text_utf8(p).splitlines()
        start = max(0, len(lines) - n_int)
        return _ok("tail", path=ws.rel(p), n=n_int, total_lines=len(lines),
                   lines=[{"line": start + i + 1, "text": t} for i, t in enumerate(lines[start:])])

    @tool("grep")
    @_guard
    def tool_grep(pattern: str, path: str = ".", recursive: bool = True, max_matches: int = 50,
                  regex: bool = False, ignore_case: bool = True) -> str:
        """Search for a literal substring (or a regex if regex=true) in a file or folder.

        Args:
            pattern: text to find.
            path: workspace-relative file or folder (default: whole workspace).
            recursive: descend into subfolders when path is a folder.
            max_matches: limit on returned matches (1-200); remaining matches are counted.
            regex: treat pattern as a Python regular expression.
            ignore_case: case-insensitive match (default true).
        Returns matches as {path, line (1-based), text} plus total_matches and remaining."""
        if not pattern:
            raise ToolError("INVALID_PATTERN", "pattern must be non-empty.")
        limit = max(1, min(int(max_matches), MAX_GREP_MATCHES))
        root = ws.resolve(path)
        if not root.exists():
            raise ToolError("NOT_FOUND", f"No such file or folder: {path}")
        flags = re.IGNORECASE if ignore_case else 0
        try:
            rx = re.compile(pattern if regex else re.escape(pattern), flags)
        except re.error as e:
            raise ToolError("INVALID_PATTERN", f"Bad regex: {e}")
        if root.is_file():
            files = [root]
        else:
            it = root.rglob("*") if recursive else root.glob("*")
            files = sorted((f for f in it if f.is_file() and f.resolve().is_relative_to(ws.root)),
                           key=lambda f: ws.rel(f))  # links leading outside the root are skipped
        matches, total, skipped = [], 0, []
        for f in files:
            try:
                if f.resolve() != f and not f.resolve().is_relative_to(ws.root):
                    continue  # symlink escaping the workspace
                if ws.rel(f).split("/", 1)[0] in ws.PROTECTED_DIRS:
                    continue  # Lab 2: harness state is not searchable by file tools
                text = f.read_bytes().decode("utf-8")
            except UnicodeDecodeError:
                skipped.append(ws.rel(f))
                continue
            for i, line in enumerate(text.splitlines(), start=1):
                if rx.search(line):
                    total += 1
                    if len(matches) < limit:
                        matches.append({"path": ws.rel(f), "line": i, "text": line[:300]})
        return _ok("grep", pattern=pattern, path=ws.rel(root), matches=matches,
                   total_matches=total, remaining=total - len(matches),
                   truncated=total > len(matches), skipped_non_utf8=skipped[:20])

    @tool("ls")
    @_guard
    def tool_ls(path: str = ".") -> str:
        """List one directory level: name, type (file/dir), size_bytes and path, sorted
        with folders first then by name. Always reads the disk, so newly added files appear."""
        p = ws.resolve(path)
        if not p.exists():
            raise ToolError("NOT_FOUND", f"No such folder: {path}")
        if not p.is_dir():
            raise ToolError("NOT_A_DIRECTORY", f"'{path}' is a file; use cat/head.")
        entries = []
        for child in p.iterdir():
            is_dir = child.is_dir()
            entries.append({
                "name": child.name,
                "type": "dir" if is_dir else "file",
                "size_bytes": None if is_dir else child.stat().st_size,
                "path": ws.rel(child) if child.resolve().is_relative_to(ws.root) else None,
            })
        entries.sort(key=lambda e: (e["type"] != "dir", e["name"].casefold()))
        return _ok("ls", path=ws.rel(p), count=len(entries), entries=entries[:MAX_LS_ENTRIES],
                   truncated=len(entries) > MAX_LS_ENTRIES)

    @tool("write")
    @_guard
    def tool_write(path: str, content: str, mode: Literal["create", "overwrite", "append"] = "create") -> str:
        """Write UTF-8 text inside the workspace, creating missing parent folders.

        mode: "create" (fail if the file exists), "overwrite" or "append".
        Use for folder descriptions (e.g. data/courses/README.md) and other new artifacts.
        Do not use it to move documents (use move) or to edit catalog.json (use catalog_* tools)."""
        p = ws.resolve(path)
        if p == ws.catalog_path:
            raise ToolError("PROTECTED_FILE", "catalog.json is maintained by move and the catalog_* tools.")
        if p == ws.root or p.is_dir():
            raise ToolError("IS_A_DIRECTORY", f"'{path}' is a directory.")
        if len(content) > MAX_WRITE_CHARS:
            raise ToolError("TOO_LARGE", f"content exceeds {MAX_WRITE_CHARS} characters.")
        if mode not in ("create", "overwrite", "append"):
            raise ToolError("INVALID_MODE", "mode must be create, overwrite or append.")
        existed = p.exists()
        if mode == "create" and existed:
            raise ToolError("CONFLICT", f"'{ws.rel(p)}' already exists; use mode='overwrite' or 'append', "
                            "or pick another name.", suggested_path=ws.rel(_suggest_free_name(p)))
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "a" if mode == "append" else "w", encoding="utf-8", newline="") as fh:
            fh.write(content)
        return _ok("write", path=ws.rel(p), mode=mode, existed_before=existed,
                   size_bytes=p.stat().st_size)

    @tool("move")
    @_guard
    def tool_move(source: str, destination: str) -> str:
        """Move a document from input/ into data/, or between folders of data/.

        destination may be a full file path ("data/courses/x.md") or a folder ending with "/"
        ("data/courses/"), in which case the file name is kept. Missing parent folders are created.
        Never overwrites: an existing destination returns a CONFLICT error with a suggested free name.
        The catalog is updated automatically (stable document_id, current_path, content_hash).
        If the document was already indexed, the result has es_sync="pending": call the MCP
        update_document_path tool next, then catalog_mark_synced."""
        src = _existing_file(ws, source)
        if ws.area(src) not in ("input", "data"):
            raise ToolError("INVALID_SOURCE", "Only files under input/ or data/ can be moved.")
        dest_raw = destination.strip().replace("\\", "/")
        dest = ws.resolve(dest_raw)
        if dest_raw.endswith("/") or dest.is_dir():
            dest = dest / src.name
        if ws.area(dest) != "data":
            raise ToolError("INVALID_DESTINATION", "Documents can only be moved into data/ (data/<folder>/<file>).")
        if ws.rel(dest).count("/") < 2:
            raise ToolError("INVALID_DESTINATION", "Put documents in a topic folder, e.g. data/courses/file.md.")
        if dest == src:
            raise ToolError("SAME_PATH", "Source and destination are the same file.")
        if dest.exists():
            raise ToolError("CONFLICT", f"Destination '{ws.rel(dest)}' already exists; nothing was moved. "
                            "Choose another name or ask the user.",
                            suggested_destination=ws.rel(_suggest_free_name(dest)))
        old_rel = ws.rel(src)
        before_hash = file_hash(src)
        dupes = [d["current_path"] for d in catalog.by_hash(before_hash) if d["current_path"] != old_rel]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dest))
        if src.exists() or file_hash(dest) != before_hash:
            raise ToolError("MOVE_VERIFY_FAILED", "Move could not be verified; check both paths.")
        # Remove empty source folders left in input/ (e.g. input/team_a/).
        parent = src.parent
        while (not ws.is_source_root(parent) and ws.area(parent) == "input" and parent.exists()
               and not any(parent.iterdir())):
            parent.rmdir()
            parent = parent.parent
        category = ws.rel(dest).split("/")[1]
        entry, created = catalog.register_move(old_rel, dest, category)
        return _ok(
            "move", old_path=old_rel, new_path=ws.rel(dest), document_id=entry["document_id"],
            content_hash=entry["content_hash"], catalog_entry_created=created,
            indexing_status=entry["indexing_status"], es_sync=entry["es_sync"],
            duplicate_content_of=dupes or None,
            next_step=("Document is indexed: call update_document_path(document_id, new_path) via MCP, "
                       "then catalog_mark_synced.") if entry["es_sync"] == "pending" else None,
        )

    @tool("web_fetch")
    @_guard
    def tool_web_fetch(url: str) -> str:
        """Fetch a known http(s) text/HTML URL (10 s timeout, 200 KB limit).

        Returns original url, final url (after redirects), status, content_type, text and a
        truncation flag. HTTP errors and timeouts are returned as error observations.
        Optional capability: not needed for organizing files."""
        if not re.match(r"^https?://", url or "", re.I):
            raise ToolError("INVALID_URL", "Only http:// and https:// URLs are supported.")
        try:
            with httpx.Client(timeout=WEB_TIMEOUT_S, follow_redirects=True, max_redirects=5) as client:
                with client.stream("GET", url, headers={"User-Agent": "lab1-file-organizer/1.0"}) as r:
                    buf = bytearray()
                    truncated = False
                    for chunk in r.iter_bytes():
                        buf.extend(chunk)
                        if len(buf) > WEB_MAX_BYTES:
                            truncated = True
                            del buf[WEB_MAX_BYTES:]
                            break
                    ctype = r.headers.get("content-type", "")
                    status, final_url = r.status_code, str(r.url)
        except httpx.TimeoutException:
            raise ToolError("TIMEOUT", f"Request timed out after {WEB_TIMEOUT_S:.0f}s.", url=url)
        except httpx.HTTPError as e:
            raise ToolError("NETWORK_ERROR", f"{type(e).__name__}: {e}", url=url)
        if ctype and not any(t in ctype for t in ("text/", "json", "xml", "html")):
            raise ToolError("UNSUPPORTED_CONTENT", f"Content-Type '{ctype}' is not text/HTML.",
                            url=url, final_url=final_url, status=status)
        text = buf.decode(r.encoding or "utf-8", errors="replace")
        if len(text) > MAX_READ_CHARS:
            text, truncated = text[:MAX_READ_CHARS], True
        if status >= 400:
            return _err("web_fetch", "HTTP_ERROR", f"HTTP {status}", url=url, final_url=final_url,
                        status=status, text=text[:500])
        return _ok("web_fetch", url=url, final_url=final_url, status=status, content_type=ctype,
                   text=text, truncated=truncated)

    return [tool_cat, tool_head, tool_tail, tool_grep, tool_ls, tool_write, tool_move, tool_web_fetch]


def build_catalog_tools(ws: Workspace, catalog: Catalog) -> list[StructuredTool]:
    @tool("catalog_list")
    @_guard
    def tool_catalog_list(folder: Optional[str] = None, indexing_status: Optional[str] = None,
                          es_sync: Optional[Literal["ok", "pending"]] = None) -> str:
        """List catalog documents (document_id, current_path, title, category, indexing_status,
        es_sync, excerpt_count). Optional filters: folder prefix (e.g. "data/courses"),
        indexing_status (not_indexed | indexed | error | skipped_empty) and es_sync (ok | pending).
        Always also returns needs_attention: documents with es_sync="pending" (moved after
        indexing, Elasticsearch path not yet updated) or indexing_status="error"."""
        all_docs = catalog.documents()
        attention = [{"document_id": d["document_id"], "current_path": d["current_path"],
                      "problem": "es_sync_pending" if d.get("es_sync") == "pending" else "indexing_error",
                      "last_error": d.get("last_error")}
                     for d in all_docs if d.get("es_sync") == "pending" or d["indexing_status"] == "error"]
        docs = all_docs
        if folder:
            prefix = folder.strip().replace("\\", "/").removeprefix("workspace/").rstrip("/") + "/"
            docs = [d for d in docs if d["current_path"].startswith(prefix)]
        if indexing_status:
            docs = [d for d in docs if d["indexing_status"] == indexing_status]
        if es_sync:
            docs = [d for d in docs if d.get("es_sync") == es_sync]
        keys = ("document_id", "current_path", "original_path", "title", "category",
                "content_hash", "indexing_status", "es_sync", "excerpt_count", "notes")
        return _ok("catalog_list", count=len(docs), documents=[{k: d.get(k) for k in keys} for d in docs],
                   needs_attention=attention)

    @tool("catalog_get")
    @_guard
    def tool_catalog_get(document_id_or_path: str) -> str:
        """Get the full catalog entry by document_id or by current workspace-relative path."""
        d = catalog.find(document_id_or_path)
        if not d:
            raise ToolError("NOT_IN_CATALOG", f"No catalog entry for '{document_id_or_path}'.")
        return _ok("catalog_get", document=d)

    @tool("catalog_update")
    @_guard
    def tool_catalog_update(document_id: str, title: Optional[str] = None,
                            category: Optional[str] = None, notes: Optional[str] = None) -> str:
        """Update descriptive metadata (title, category, notes - e.g. why an ambiguous file was
        classified this way). Paths and hashes are maintained by move and cannot be set here."""
        d = catalog.update_metadata(document_id, title=title, category=category, notes=notes)
        return _ok("catalog_update", document=d)

    @tool("catalog_record_indexing")
    @_guard
    def tool_catalog_record_indexing(document_id: str,
                                     status: Literal["indexed", "error", "skipped_empty", "not_indexed"],
                                     excerpt_count: Optional[int] = None, error: Optional[str] = None) -> str:
        """Record the outcome of indexing a document in Elasticsearch. Use status="indexed" only
        after upsert_excerpts returned ok=true; use status="error" with the error text otherwise."""
        d = catalog.record_indexing(document_id, status, excerpt_count=excerpt_count, error=error)
        return _ok("catalog_record_indexing", document=d)

    @tool("catalog_mark_synced")
    @_guard
    def tool_catalog_mark_synced(document_id: str, ok: bool, error: Optional[str] = None) -> str:
        """After a move of an indexed document, record whether MCP update_document_path
        succeeded (ok=true) or failed (ok=false keeps es_sync='pending' for a later retry)."""
        d = catalog.mark_synced(document_id, ok, error)
        return _ok("catalog_mark_synced", document_id=document_id, es_sync=d["es_sync"],
                   current_path=d["current_path"])

    @tool("document_info")
    @_guard
    def tool_document_info(path: str) -> str:
        """Return verifiable facts about a document before indexing: document_id, current_path,
        title, category, content_hash (sha256 of the current bytes) and line_count. The file must
        be in the catalog (i.e. already organized into data/)."""
        p = _existing_file(ws, path)
        d = catalog.find(ws.rel(p))
        if not d:
            raise ToolError("NOT_IN_CATALOG", f"'{ws.rel(p)}' is not in the catalog; organize it first with move.")
        text = read_text_utf8(p)
        return _ok("document_info", document_id=d["document_id"], current_path=d["current_path"],
                   title=d["title"], category=d["category"], content_hash=file_hash(p),
                   catalog_hash_matches=file_hash(p) == d["content_hash"],
                   line_count=len(text.splitlines()), indexing_status=d["indexing_status"],
                   es_sync=d["es_sync"])

    return [tool_catalog_list, tool_catalog_get, tool_catalog_update, tool_catalog_record_indexing,
            tool_catalog_mark_synced, tool_document_info]


def build_skill_tool(registry: SkillRegistry, on_load=None) -> StructuredTool:
    @tool("load_skill")
    @_guard
    def tool_load_skill(name: str) -> str:
        """Load the full procedure of a skill by name (see the skill list in the system prompt).
        Load a skill once, before starting the kind of task it describes."""
        skill = registry.get(name)
        if skill is None:
            raise ToolError("UNKNOWN_SKILL", f"No skill '{name}'. Available: {', '.join(registry.names())}")
        registry.loaded.add(skill.name)
        if on_load:
            on_load(skill.name)  # Lab 2: persisted so the skill gate survives restarts
        return _ok("load_skill", name=skill.name, description=skill.description, procedure=skill.body)

    return tool_load_skill
