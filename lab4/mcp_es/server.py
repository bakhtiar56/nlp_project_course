"""Thin MCP server over Elasticsearch for document excerpts (stdio transport).

Tools: upsert_excerpts, search_excerpts, update_document_path, count_excerpts, index_status.

Run standalone:  python -m mcp_es.server
Environment:     ES_URL (default http://localhost:9200), ES_INDEX (default lab1-excerpts),
                 WORKSPACE_DIR (used to verify excerpt text against the source file).

Excerpt text is always taken from the source file lines, so every stored excerpt is an exact,
verifiable piece of the document. excerpt_id = sha256(document_id|content_hash|start-end), so
re-indexing the same unchanged ranges overwrites the same records instead of duplicating them.
"""
from __future__ import annotations

import hashlib
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from elasticsearch import Elasticsearch, helpers
from elasticsearch import exceptions as es_exc
from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

ES_URL = os.environ.get("ES_URL", "http://localhost:9200")
ES_INDEX = os.environ.get("ES_INDEX", "lab4-excerpts")
WORKSPACE = Path(os.environ.get("WORKSPACE_DIR", str(PROJECT_ROOT / "workspace"))).resolve()
MAX_EXCERPT_LINES = 15  # excerpts are focused passages, not whole documents

MAPPING = {
    "settings": {"number_of_shards": 1, "number_of_replicas": 0},
    "mappings": {
        "dynamic": "strict",
        "properties": {
            "excerpt_id": {"type": "keyword"},
            "document_id": {"type": "keyword"},
            "current_path": {"type": "keyword", "fields": {"text": {"type": "text"}}},
            "title": {"type": "text", "analyzer": "english", "fields": {"raw": {"type": "keyword"}}},
            "category": {"type": "keyword"},
            "text": {"type": "text", "analyzer": "english"},
            "summary": {"type": "text", "analyzer": "english"},
            "tags": {"type": "keyword"},
            "start_line": {"type": "integer"},
            "end_line": {"type": "integer"},
            "content_hash": {"type": "keyword"},
            "indexed_at": {"type": "date"},
        },
    },
}

mcp = FastMCP("elasticsearch-excerpts")
_es: Elasticsearch | None = None


def es() -> Elasticsearch:
    global _es
    if _es is None:
        _es = Elasticsearch(ES_URL, request_timeout=10, max_retries=1, retry_on_timeout=False)
    return _es


def _error(code: str, message: str, **extra) -> dict:
    return {"ok": False, "error": {"code": code, "message": message, **extra}}


def _ensure_index() -> None:
    if not es().indices.exists(index=ES_INDEX):
        try:
            es().indices.create(index=ES_INDEX, **MAPPING)
        except es_exc.BadRequestError as e:  # created concurrently
            if "resource_already_exists" not in str(e):
                raise


def _es_call(fn):
    """Map Elasticsearch connectivity problems to error results (never mark success)."""
    def wrapper(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except es_exc.ConnectionError as e:
            return _error("ES_UNAVAILABLE", f"Elasticsearch at {ES_URL} is unreachable: {e.__class__.__name__}")
        except es_exc.ConnectionTimeout:
            return _error("ES_TIMEOUT", f"Elasticsearch at {ES_URL} timed out.")
        except es_exc.ApiError as e:
            return _error("ES_ERROR", f"{e.__class__.__name__}: {e}")
    wrapper.__name__ = fn.__name__
    wrapper.__doc__ = fn.__doc__
    wrapper.__annotations__ = fn.__annotations__
    wrapper.__wrapped__ = fn
    return wrapper


def _source_file(current_path: str) -> Path:
    rel = current_path.replace("\\", "/").removeprefix("workspace/")
    p = (WORKSPACE / rel).resolve()
    if not p.is_relative_to(WORKSPACE):
        raise ValueError("current_path escapes the workspace")
    return p


def excerpt_key(document_id: str, content_hash: str, start: int, end: int) -> str:
    return hashlib.sha256(f"{document_id}|{content_hash}|{start}-{end}".encode()).hexdigest()[:32]


def _norm(s: str) -> str:
    return " ".join(s.split())


class ExcerptIn(BaseModel):
    start_line: int = Field(description="First line of the excerpt, 1-based, inclusive.")
    end_line: int = Field(description="Last line of the excerpt, 1-based, inclusive.")
    text: Optional[str] = Field(default=None, description="Optional copy of the lines; if given it must "
                                "match the source lines (whitespace-insensitive). Stored text always "
                                "comes from the file.")
    summary: Optional[str] = Field(default=None, description="Optional one-sentence summary.")
    tags: Optional[list[str]] = Field(default=None, description="Optional keywords.")


@mcp.tool()
@_es_call
def upsert_excerpts(document_id: str, current_path: str, title: str, category: str,
                    content_hash: str, excerpts: list[ExcerptIn]) -> dict:
    """Insert or update excerpts of one document in Elasticsearch.

    document_id/current_path/title/category/content_hash come from the catalog
    (document_info tool). Each excerpt is a 1-based inclusive line range (max 15 lines);
    the stored text is read from the source file, verified against content_hash. Stable
    excerpt ids make repeated indexing of unchanged ranges an update, not a duplicate.
    Returns created/updated counts and the stored excerpts."""
    try:
        src = _source_file(current_path)
    except ValueError as e:
        return _error("INVALID_PATH", str(e))
    if not src.is_file():
        return _error("SOURCE_NOT_FOUND", f"Source file '{current_path}' does not exist in the workspace.")
    raw = src.read_bytes()
    actual_hash = "sha256:" + hashlib.sha256(raw).hexdigest()
    if actual_hash != content_hash:
        return _error("HASH_MISMATCH", "content_hash does not match the current file bytes; "
                      "call document_info again.", actual_hash=actual_hash)
    lines = raw.decode("utf-8").splitlines()
    if not lines or not any(l.strip() for l in lines):
        return _error("EMPTY_DOCUMENT", "Document is empty; empty excerpts are not indexed.")
    if not excerpts:
        return _error("NO_EXCERPTS", "Provide at least one excerpt line range.")

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    actions, stored, problems = [], [], []
    for ex in excerpts:
        ex = ex if isinstance(ex, ExcerptIn) else ExcerptIn(**ex)
        s, e = ex.start_line, ex.end_line
        if s < 1 or e < s or e > len(lines):
            problems.append(f"lines {s}-{e} outside 1-{len(lines)}")
            continue
        if e - s + 1 > MAX_EXCERPT_LINES:
            problems.append(f"lines {s}-{e} longer than {MAX_EXCERPT_LINES} lines")
            continue
        text = "\n".join(lines[s - 1:e])
        if not text.strip():
            problems.append(f"lines {s}-{e} are blank")
            continue
        if ex.text and _norm(ex.text) != _norm(text):
            problems.append(f"lines {s}-{e}: provided text does not match the source; use the file lines")
            continue
        eid = excerpt_key(document_id, content_hash, s, e)
        doc = {
            "excerpt_id": eid, "document_id": document_id, "current_path": current_path.removeprefix("workspace/"),
            "title": title, "category": category, "text": text, "summary": ex.summary,
            "tags": ex.tags or [], "start_line": s, "end_line": e, "content_hash": content_hash,
            "indexed_at": now,
        }
        actions.append({"_op_type": "index", "_index": ES_INDEX, "_id": eid, "_source": doc})
        stored.append({"excerpt_id": eid, "start_line": s, "end_line": e, "chars": len(text)})
    if problems and not actions:
        return _error("INVALID_EXCERPTS", "; ".join(problems))

    _ensure_index()
    created = updated = 0
    errors = []
    for ok, item in helpers.streaming_bulk(es(), actions, refresh="wait_for", raise_on_error=False):
        res = item.get("index", {})
        if not ok:
            errors.append(str(res.get("error")))
        elif res.get("result") == "created":
            created += 1
        else:
            updated += 1
    if errors:
        return _error("BULK_ERRORS", f"{len(errors)} excerpt(s) failed", details=errors[:5],
                      created=created, updated=updated)
    total_for_doc = es().count(index=ES_INDEX, query={"term": {"document_id": document_id}})["count"]
    return {"ok": True, "index": ES_INDEX, "document_id": document_id, "created": created,
            "updated": updated, "excerpts": stored, "excerpt_count_for_document": total_for_doc,
            "skipped": problems or None}


@mcp.tool()
@_es_call
def search_excerpts(query: str, size: int = 5, category: Optional[str] = None,
                    document_id: Optional[str] = None) -> dict:
    """Lexical (BM25) search over indexed excerpts. Searches text, title, summary, tags and path.

    Optional filters: category, document_id. Returns hits with excerpt_id, document_id,
    current_path, title, category, start_line, end_line, text and score, so the source file
    can be opened with cat/head at current_path."""
    if not query or not query.strip():
        return _error("INVALID_QUERY", "query must be non-empty")
    if not es().indices.exists(index=ES_INDEX):
        return {"ok": True, "index": ES_INDEX, "total": 0, "hits": [], "note": "index does not exist yet"}
    filters = []
    if category:
        filters.append({"term": {"category": category}})
    if document_id:
        filters.append({"term": {"document_id": document_id}})
    body_query = {"bool": {
        "must": [{"multi_match": {"query": query, "fields": ["text^2", "title^1.5", "summary", "tags",
                                                               "current_path.text"]}}],
        "filter": filters,
    }}
    res = es().search(index=ES_INDEX, query=body_query, size=max(1, min(int(size), 20)),
                      highlight={"fields": {"text": {"number_of_fragments": 1, "fragment_size": 160}}})
    hits = []
    for h in res["hits"]["hits"]:
        s = h["_source"]
        hits.append({k: s.get(k) for k in ("excerpt_id", "document_id", "current_path", "title", "category",
                                           "start_line", "end_line", "text", "summary", "content_hash")}
                    | {"score": round(h["_score"], 3),
                       "highlight": (h.get("highlight", {}).get("text") or [None])[0]})
    return {"ok": True, "index": ES_INDEX, "query": query, "total": res["hits"]["total"]["value"], "hits": hits}


@mcp.tool()
@_es_call
def update_document_path(document_id: str, new_path: str) -> dict:
    """After a document is moved, set current_path on all of its excerpts. The category is
    derived from the path (data/<category>/...), the same rule the catalog uses, so search
    results and the catalog never disagree. Returns how many excerpt records were updated."""
    new_path = new_path.replace("\\", "/").removeprefix("workspace/")
    parts = new_path.split("/")
    category = parts[1] if len(parts) >= 3 and parts[0] == "data" else None
    try:
        if not _source_file(new_path).is_file():
            return _error("SOURCE_NOT_FOUND", f"'{new_path}' does not exist; refusing to point excerpts at it.")
    except ValueError as e:
        return _error("INVALID_PATH", str(e))
    if not es().indices.exists(index=ES_INDEX):
        return {"ok": True, "updated": 0, "note": "index does not exist yet"}
    script = "ctx._source.current_path = params.p;"
    params = {"p": new_path}
    if category:
        script += " ctx._source.category = params.c;"
        params["c"] = category
    res = es().update_by_query(index=ES_INDEX, query={"term": {"document_id": document_id}},
                               script={"source": script, "params": params}, refresh=True, conflicts="proceed")
    return {"ok": True, "document_id": document_id, "new_path": new_path, "category": category,
            "updated": res.get("updated", 0), "failures": res.get("failures") or None}


@mcp.tool()
@_es_call
def count_excerpts(document_id: Optional[str] = None) -> dict:
    """Count excerpt records, optionally for one document_id (useful to verify deduplication)."""
    if not es().indices.exists(index=ES_INDEX):
        return {"ok": True, "index": ES_INDEX, "count": 0}
    q = {"term": {"document_id": document_id}} if document_id else {"match_all": {}}
    return {"ok": True, "index": ES_INDEX, "document_id": document_id,
            "count": es().count(index=ES_INDEX, query=q)["count"]}


@mcp.tool()
@_es_call
def index_status() -> dict:
    """Report Elasticsearch connectivity, the index name and per-document excerpt counts."""
    info = es().info()
    if not es().indices.exists(index=ES_INDEX):
        return {"ok": True, "es_version": info["version"]["number"], "index": ES_INDEX, "exists": False}
    agg = es().search(index=ES_INDEX, size=0, aggs={"docs": {"terms": {"field": "document_id", "size": 200},
                                                             "aggs": {"path": {"terms": {"field": "current_path", "size": 3}}}}})
    docs = [{"document_id": b["key"], "excerpts": b["doc_count"],
             "current_path": [p["key"] for p in b["path"]["buckets"]]}
            for b in agg["aggregations"]["docs"]["buckets"]]
    return {"ok": True, "es_version": info["version"]["number"], "index": ES_INDEX, "exists": True,
            "total_excerpts": es().count(index=ES_INDEX)["count"], "documents": docs}


# Lab 3: L0/L1/L2 levels
_LEVEL_INDEX = None


def _levels():
    """Lazy: navsearch level index + embedder over the same workspace (levels/ written by write_l1)."""
    global _LEVEL_INDEX
    from navsearch.config import load_nav_config
    from navsearch.embed import Embedder
    from navsearch.es_index import LevelIndex
    from navsearch.levels import Levels
    from organizer.catalog import Catalog
    from organizer.workspace import Workspace
    if _LEVEL_INDEX is None:
        cfg = load_nav_config()
        _LEVEL_INDEX = LevelIndex(cfg, Embedder(cfg, WORKSPACE / ".harness" / "embeddings.db"))
    ws = Workspace(WORKSPACE)
    return _LEVEL_INDEX, Levels(ws, Catalog(ws))


@mcp.tool()
@_es_call
def index_levels(document_id: str) -> dict:
    """Index one document's L0 record, L1 record (summary/structure + embedding) and all its L2
    fragments (text + embeddings) into the level indices. Reads levels/l1 and levels/l2 written by
    write_l1; record ids are document_id / fragment_id, so repeating it never duplicates."""
    idx, levels = _levels()
    try:
        res = idx.index_document(levels, document_id)
    except Exception as exc:  # noqa: BLE001 - embedding/API problems become observations
        return _error("INDEX_FAILED", f"{type(exc).__name__}: {str(exc)[:300]}")
    res["embed_usage"] = idx.embedder.take_usage()
    res["index_counts"] = idx.counts()
    return res


@mcp.tool()
@_es_call
def levels_status() -> dict:
    """Counts of L0/L1/L2 records in Elasticsearch and the embedding configuration."""
    idx, levels = _levels()
    l0 = levels.write_l0()
    return {"ok": True, "es_counts": idx.counts(), "config": idx.cfg.public(),
            "levels_on_disk": {"documents": l0["documents"], "fragments": l0["fragments"], "folders": l0["folders"]}}


def main() -> None:
    import logging
    for noisy in ("elastic_transport", "elasticsearch", "mcp", "mcp.server.lowlevel.server"):
        logging.getLogger(noisy).setLevel(logging.ERROR)
    print(f"[mcp_es] index={ES_INDEX} es={ES_URL} workspace={WORKSPACE}", file=sys.stderr)
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
