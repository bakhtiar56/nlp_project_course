"""Elasticsearch MCP server: upsert/search/dedup/path-sync through a real MCP stdio session.

Requires Elasticsearch at ES_URL (docker compose up -d); skipped otherwise. Uses a
separate test index and a temporary workspace so the teaching index is untouched.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ES_URL = os.environ.get("ES_URL", "http://localhost:9200")
TEST_INDEX = "lab1-excerpts-test"


def es_up() -> bool:
    import httpx
    try:
        return httpx.get(ES_URL, timeout=3).status_code == 200
    except httpx.HTTPError:
        return False


pytestmark = pytest.mark.skipif(not es_up(), reason=f"Elasticsearch not reachable at {ES_URL}")


async def _with_session(ws: Path, fn):
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langchain_mcp_adapters.tools import load_mcp_tools
    env = dict(os.environ, ES_URL=ES_URL, ES_INDEX=TEST_INDEX, WORKSPACE_DIR=str(ws))
    client = MultiServerMCPClient({"es": {"transport": "stdio", "command": sys.executable,
                                          "args": ["-m", "mcp_es.server"], "cwd": str(ROOT), "env": env}})
    async with client.session("es") as session:
        tools = {t.name: t for t in await load_mcp_tools(session)}
        return await fn(tools)


async def _call(tool, **kwargs) -> dict:
    res = await tool.ainvoke(kwargs)
    text = res if isinstance(res, str) else "".join(b.get("text", "") for b in res)
    return json.loads(text)


@pytest.fixture()
def ws(tmp_path):
    from elasticsearch import Elasticsearch
    Elasticsearch(ES_URL).options(ignore_status=404).indices.delete(index=TEST_INDEX)
    d = tmp_path / "data" / "courses"
    d.mkdir(parents=True)
    (d / "idx.md").write_text("# Inverted index\n\nMaps terms to postings lists.\nPostings are sorted by doc id.\n",
                              encoding="utf-8")
    (tmp_path / "data" / "projects").mkdir()
    (tmp_path / "data" / "empty.md").write_bytes(b"")
    yield tmp_path
    Elasticsearch(ES_URL).options(ignore_status=404).indices.delete(index=TEST_INDEX)


def _hash(p: Path) -> str:
    return "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()


def test_mcp_upsert_search_dedup_and_move(ws):
    src = ws / "data" / "courses" / "idx.md"
    h = _hash(src)
    args = dict(document_id="doc-1", current_path="data/courses/idx.md", title="Inverted index",
                category="courses", content_hash=h,
                excerpts=[{"start_line": 1, "end_line": 4, "summary": "definition", "tags": ["index"]}])

    async def scenario(t):
        out = {}
        out["first"] = await _call(t["upsert_excerpts"], **args)
        out["second"] = await _call(t["upsert_excerpts"], **args)
        out["count"] = await _call(t["count_excerpts"], document_id="doc-1")
        out["search"] = await _call(t["search_excerpts"], query="postings lists")
        # move the file, then sync the path through MCP
        new = ws / "data" / "projects" / "idx.md"
        src.rename(new)
        out["sync"] = await _call(t["update_document_path"], document_id="doc-1", new_path="data/projects/idx.md")
        out["search2"] = await _call(t["search_excerpts"], query="postings", category="projects")
        out["bad_hash"] = await _call(t["upsert_excerpts"], **(args | {"current_path": "data/projects/idx.md",
                                                                       "content_hash": "sha256:00"}))
        out["bad_text"] = await _call(t["upsert_excerpts"], **(args | {
            "current_path": "data/projects/idx.md",
            "excerpts": [{"start_line": 1, "end_line": 1, "text": "something else"}]}))
        out["bad_range"] = await _call(t["upsert_excerpts"], **(args | {
            "current_path": "data/projects/idx.md", "excerpts": [{"start_line": 3, "end_line": 99}]}))
        out["empty"] = await _call(t["upsert_excerpts"], **(args | {
            "current_path": "data/empty.md", "content_hash": _hash(ws / "data" / "empty.md")}))
        return out

    out = asyncio.run(_with_session(ws, scenario))
    assert out["first"]["ok"] and out["first"]["created"] == 1
    assert out["second"]["ok"] and out["second"]["created"] == 0 and out["second"]["updated"] == 1
    assert out["count"]["count"] == 1  # no duplicates on repeat
    hit = out["search"]["hits"][0]
    assert hit["current_path"] == "data/courses/idx.md" and hit["start_line"] == 1 and hit["end_line"] == 4
    moved = ws / "data" / "projects" / "idx.md"
    assert hit["text"] == "\n".join(moved.read_text(encoding="utf-8").splitlines()[0:4])
    assert out["sync"]["ok"] and out["sync"]["updated"] == 1 and out["sync"]["category"] == "projects"
    assert out["search2"]["hits"][0]["current_path"] == "data/projects/idx.md"
    assert out["bad_hash"]["error"]["code"] == "HASH_MISMATCH"
    assert out["bad_text"]["error"]["code"] == "INVALID_EXCERPTS"
    assert out["bad_range"]["error"]["code"] == "INVALID_EXCERPTS"
    assert out["empty"]["error"]["code"] == "EMPTY_DOCUMENT"


def test_mcp_reports_es_unavailable(ws):
    """Point the server at a closed port: tools must return ES_UNAVAILABLE, not success."""
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langchain_mcp_adapters.tools import load_mcp_tools

    async def run():
        env = dict(os.environ, ES_URL="http://127.0.0.1:9", ES_INDEX=TEST_INDEX, WORKSPACE_DIR=str(ws))
        client = MultiServerMCPClient({"es": {"transport": "stdio", "command": sys.executable,
                                              "args": ["-m", "mcp_es.server"], "cwd": str(ROOT), "env": env}})
        async with client.session("es") as session:
            tools = {t.name: t for t in await load_mcp_tools(session)}
            return await _call(tools["search_excerpts"], query="index")

    r = asyncio.run(run())
    assert r["ok"] is False and r["error"]["code"] == "ES_UNAVAILABLE"
