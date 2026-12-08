"""Tool contracts on fixed files: cat, head, tail, grep, ls, write, move, web_fetch + safety."""
from __future__ import annotations

import http.server
import json
import os
import threading
import time
from pathlib import Path

import pytest

from organizer.catalog import Catalog
from organizer.tools import build_catalog_tools, build_file_tools
from organizer.workspace import Workspace, file_hash


@pytest.fixture()
def ws(tmp_path: Path):
    w = Workspace(tmp_path / "workspace")
    w.ensure_layout()
    (w.input_dir / "a.md").write_text("line1\nline2\nline3\nline4\nline5\n", encoding="utf-8")
    (w.input_dir / "empty.md").write_bytes(b"")
    (w.input_dir / "sub").mkdir()
    (w.input_dir / "sub" / "b.txt").write_text("alpha index\nbeta\nINDEX gamma\n", encoding="utf-8")
    (w.input_dir / "x").mkdir()
    (w.input_dir / "x" / "notes.md").write_text("team x\n", encoding="utf-8")
    (w.input_dir / "y").mkdir()
    (w.input_dir / "y" / "notes.md").write_text("team y\n", encoding="utf-8")
    (tmp_path / "secret.txt").write_text("outside", encoding="utf-8")
    return w


@pytest.fixture()
def tools(ws):
    cat = Catalog(ws)
    return {t.name: t for t in build_file_tools(ws, cat) + build_catalog_tools(ws, cat)}


def call(tools, name, **kwargs) -> dict:
    return json.loads(tools[name].invoke(kwargs))


# cat
def test_cat_reads_text(tools):
    r = call(tools, "cat", path="input/a.md")
    assert r["ok"] and r["path"] == "input/a.md" and r["text"].startswith("line1") and r["truncated"] is False


def test_cat_accepts_workspace_prefix(tools):
    assert call(tools, "cat", path="workspace/input/a.md")["ok"]


def test_cat_truncates_large(tools, ws):
    (ws.input_dir / "big.md").write_text("x" * 30_000, encoding="utf-8")
    r = call(tools, "cat", path="input/big.md")
    assert r["ok"] and r["truncated"] is True and len(r["text"]) == 20_000


def test_cat_missing_and_dir(tools):
    assert call(tools, "cat", path="input/nope.md")["error"]["code"] == "NOT_FOUND"
    assert call(tools, "cat", path="input/sub")["error"]["code"] == "IS_A_DIRECTORY"


def test_cat_non_utf8(tools, ws):
    (ws.input_dir / "bin.txt").write_bytes(b"\xff\xfe\x00bad")
    assert call(tools, "cat", path="input/bin.txt")["error"]["code"] == "NOT_UTF8"


# head / tail
def test_head(tools):
    r = call(tools, "head", path="input/a.md", n=2)
    assert [l["text"] for l in r["lines"]] == ["line1", "line2"] and r["lines"][0]["line"] == 1


def test_head_shorter_file_returns_all(tools):
    assert len(call(tools, "head", path="input/a.md", n=100)["lines"]) == 5


def test_tail_order_and_numbers(tools):
    r = call(tools, "tail", path="input/a.md", n=2)
    assert [(l["line"], l["text"]) for l in r["lines"]] == [(4, "line4"), (5, "line5")]


def test_tail_empty_file(tools):
    r = call(tools, "tail", path="input/empty.md", n=3)
    assert r["ok"] and r["lines"] == []


@pytest.mark.parametrize("bad", [0, -1, "abc", 2.5])
def test_invalid_n(tools, bad):
    for name in ("head", "tail"):
        # .func bypasses pydantic so the tool's own validation is exercised for any value.
        r = json.loads(tools[name].func(path="input/a.md", n=bad))
        assert r["ok"] is False and r["error"]["code"] == "INVALID_N"


# grep
def test_grep_recursive_literal(tools):
    r = call(tools, "grep", pattern="index", path="input")
    assert r["ok"] and r["total_matches"] == 2
    assert r["matches"][0] == {"path": "input/sub/b.txt", "line": 1, "text": "alpha index"}


def test_grep_limit_signals_remaining(tools):
    r = call(tools, "grep", pattern="line", path="input/a.md", max_matches=2)
    assert len(r["matches"]) == 2 and r["remaining"] == 3 and r["truncated"] is True


def test_grep_non_recursive(tools):
    assert call(tools, "grep", pattern="index", path="input", recursive=False)["total_matches"] == 0


def test_grep_regex_extension(tools):
    assert call(tools, "grep", pattern=r"^line[24]$", path="input/a.md", regex=True)["total_matches"] == 2


def test_grep_literal_is_not_regex(tools):
    assert call(tools, "grep", pattern="line.", path="input/a.md")["total_matches"] == 0


# ls
def test_ls_stable_order_and_types(tools):
    r = call(tools, "ls", path="input")
    names = [(e["name"], e["type"]) for e in r["entries"]]
    assert names[:3] == [("sub", "dir"), ("x", "dir"), ("y", "dir")]
    assert ("a.md", "file") in names and r["entries"][3]["size_bytes"] is not None


def test_ls_sees_new_files(tools, ws):
    before = call(tools, "ls", path="input")["count"]
    (ws.input_dir / "new.md").write_text("new", encoding="utf-8")
    assert call(tools, "ls", path="input")["count"] == before + 1


# write
def test_write_modes(tools, ws):
    assert call(tools, "write", path="data/notes/README.md", content="hi", mode="create")["ok"]
    assert call(tools, "write", path="data/notes/README.md", content="x", mode="create")["error"]["code"] == "CONFLICT"
    call(tools, "write", path="data/notes/README.md", content=" there", mode="append")
    assert (ws.data_dir / "notes" / "README.md").read_text(encoding="utf-8") == "hi there"
    call(tools, "write", path="data/notes/README.md", content="new", mode="overwrite")
    assert (ws.data_dir / "notes" / "README.md").read_text(encoding="utf-8") == "new"


def test_write_protects_catalog(tools):
    assert call(tools, "write", path="catalog.json", content="{}", mode="overwrite")["error"]["code"] == "PROTECTED_FILE"


# move
def test_move_input_to_data_preserves_content_and_catalogs(tools, ws):
    h = file_hash(ws.input_dir / "a.md")
    r = call(tools, "move", source="input/a.md", destination="data/courses/")
    assert r["ok"] and r["old_path"] == "input/a.md" and r["new_path"] == "data/courses/a.md"
    assert not (ws.input_dir / "a.md").exists()
    assert file_hash(ws.data_dir / "courses" / "a.md") == h
    entry = call(tools, "catalog_get", document_id_or_path="data/courses/a.md")["document"]
    assert entry["document_id"] == r["document_id"] and entry["original_path"] == "input/a.md"
    assert entry["content_hash"] == h and entry["category"] == "courses"


def test_move_between_data_folders_keeps_id(tools, ws):
    r1 = call(tools, "move", source="input/a.md", destination="data/courses/a.md")
    r2 = call(tools, "move", source="data/courses/a.md", destination="data/projects/")
    assert r2["ok"] and r2["document_id"] == r1["document_id"] and r2["content_hash"] == r1["content_hash"]
    assert not (ws.data_dir / "courses" / "a.md").exists()
    assert call(tools, "catalog_get", document_id_or_path=r1["document_id"])["document"]["current_path"] == "data/projects/a.md"


def test_move_conflict_no_overwrite(tools, ws):
    assert call(tools, "move", source="input/x/notes.md", destination="data/meetings/")["ok"]
    r = call(tools, "move", source="input/y/notes.md", destination="data/meetings/")
    assert r["ok"] is False and r["error"]["code"] == "CONFLICT"
    assert r["error"]["suggested_destination"] == "data/meetings/notes_2.md"
    assert (ws.input_dir / "y" / "notes.md").exists()  # nothing moved
    assert (ws.data_dir / "meetings" / "notes.md").read_text(encoding="utf-8") == "team x\n"


def test_move_empty_file_cataloged_as_skipped(tools):
    r = call(tools, "move", source="input/empty.md", destination="data/unsorted/")
    assert r["ok"] and r["indexing_status"] == "skipped_empty"


def test_move_indexed_document_sets_pending_sync(tools, ws):
    r = call(tools, "move", source="input/a.md", destination="data/courses/")
    call(tools, "catalog_record_indexing", document_id=r["document_id"], status="indexed", excerpt_count=2)
    r2 = call(tools, "move", source="data/courses/a.md", destination="data/projects/")
    assert r2["es_sync"] == "pending" and r2["next_step"]
    listing = call(tools, "catalog_list", indexing_status="not_indexed")  # filter must not hide it
    assert [a["problem"] for a in listing["needs_attention"]] == ["es_sync_pending"]
    assert call(tools, "catalog_list", es_sync="pending")["count"] == 1
    call(tools, "catalog_mark_synced", document_id=r["document_id"], ok=True)
    assert call(tools, "catalog_list")["needs_attention"] == []
    assert call(tools, "catalog_get", document_id_or_path=r["document_id"])["document"]["es_sync"] == "ok"


def test_move_rejects_bad_destinations(tools):
    assert call(tools, "move", source="input/a.md", destination="input/other.md")["error"]["code"] == "INVALID_DESTINATION"
    assert call(tools, "move", source="input/a.md", destination="data/a.md")["error"]["code"] == "INVALID_DESTINATION"
    assert call(tools, "move", source="input/missing.md", destination="data/c/")["error"]["code"] == "NOT_FOUND"


def test_move_removes_empty_input_subfolder(tools, ws):
    call(tools, "move", source="input/x/notes.md", destination="data/meetings/x_notes.md")
    assert not (ws.input_dir / "x").exists()


def test_parallel_moves_keep_catalog_consistent(tools, ws):
    """ToolNode runs one message's tool calls in parallel threads; moves must not race."""
    from concurrent.futures import ThreadPoolExecutor
    for i in range(20):
        (ws.input_dir / f"p{i}.md").write_text(f"doc {i}\n", encoding="utf-8")
    with ThreadPoolExecutor(max_workers=10) as pool:
        results = list(pool.map(lambda i: call(tools, "move", source=f"input/p{i}.md",
                                               destination=f"data/d{i % 3}/"), range(20)))
    assert all(r["ok"] for r in results), [r for r in results if not r["ok"]]
    docs = call(tools, "catalog_list")["documents"]
    assert len([d for d in docs if d["current_path"].split("/")[-1].startswith("p")]) == 20
    assert len({d["document_id"] for d in docs}) == len(docs)


# containment
@pytest.mark.parametrize("path", ["../secret.txt", "input/../../secret.txt", "/etc/passwd", "C:/Windows/win.ini"])
def test_path_escape_forbidden(tools, path):
    r = call(tools, "cat", path=path)
    assert r["ok"] is False and r["error"]["code"] == "OUTSIDE_WORKSPACE"


def test_symlink_escape_forbidden(tools, ws, tmp_path):
    link = ws.input_dir / "link.txt"
    try:
        os.symlink(tmp_path / "secret.txt", link)
    except (OSError, NotImplementedError):
        pytest.skip("creating symlinks needs Developer Mode/admin on Windows")
    r = call(tools, "cat", path="input/link.txt")
    assert r["ok"] is False and r["error"]["code"] == "OUTSIDE_WORKSPACE"


def test_move_cannot_escape(tools):
    r = call(tools, "move", source="input/a.md", destination="../stolen.md")
    assert r["error"]["code"] == "OUTSIDE_WORKSPACE"


# web_fetch (local fixture server)
class _Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802
        if self.path == "/ok":
            body = b"<html><body>hello fixture</body></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/redirect":
            self.send_response(302)
            self.send_header("Location", "/ok")
            self.end_headers()
        elif self.path == "/slow":
            time.sleep(12)
            self.send_response(200)
            self.end_headers()
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"not found")

    def log_message(self, *a):
        pass


@pytest.fixture(scope="module")
def server():
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    srv.daemon_threads = True
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def test_web_fetch_success_and_redirect(tools, server):
    r = call(tools, "web_fetch", url=f"{server}/redirect")
    assert r["ok"] and r["status"] == 200 and "hello fixture" in r["text"]
    assert r["url"].endswith("/redirect") and r["final_url"].endswith("/ok") and r["truncated"] is False


def test_web_fetch_http_error(tools, server):
    r = call(tools, "web_fetch", url=f"{server}/missing")
    assert r["ok"] is False and r["error"]["code"] == "HTTP_ERROR" and r["error"]["status"] == 404


def test_web_fetch_timeout(tools, server, monkeypatch):
    import organizer.tools as t
    monkeypatch.setattr(t, "WEB_TIMEOUT_S", 1.0)
    r = call(tools, "web_fetch", url=f"{server}/slow")
    assert r["ok"] is False and r["error"]["code"] == "TIMEOUT"


def test_web_fetch_invalid_url(tools):
    assert call(tools, "web_fetch", url="file:///etc/passwd")["error"]["code"] == "INVALID_URL"
