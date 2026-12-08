"""Independent web research tools: web_search, URL queue management and an accounted web_fetch.

The user gives a topic, never URLs. The agent formulates queries; every result goes into a
persistent, de-duplicated queue (discovered -> selected/rejected -> running -> done/error) with
the discovering query and the selection/rejection reason. Fetched pages are stored as long
material in data/web/ (Lab 1 catalog format) plus a raw-bytes artifact.
"""
from __future__ import annotations

import functools
import json
import re
from pathlib import Path
from typing import Literal, Optional

from langchain_core.tools import tool

from organizer.tools import _err, _ok
from organizer.workspace import ToolError, sha256_bytes

from .context import HarnessContext
from .web import BudgetDenied, SearchError, accounted_fetch, html_to_text, make_provider, normalize_url, norm_query

MAX_SEARCH_RESULTS = 10
EXCERPT_CHARS = 900


def _aguard(fn):
    name = fn.__name__

    @functools.wraps(fn)
    async def wrapper(*a, **kw):
        try:
            return await fn(*a, **kw)
        except ToolError as e:
            return _err(name, e.code, e.message, **e.details)
        except Exception as e:  # noqa: BLE001
            return _err(name, "INTERNAL_ERROR", f"{type(e).__name__}: {e}")
    return wrapper


def _slug(s: str, n: int = 50) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:n] or "page"


def build_research_tools(ctx: HarnessContext, fixtures_dir: Path):
    store, tid, ws = ctx.store, ctx.task_id, ctx.workspace
    provider_name = ctx.task().get("search_provider") or "auto"
    provider = make_provider(provider_name, fixtures_dir, ctx.limits.http_timeout_s)

    def _url_view(u: dict, brief=True) -> dict:
        keys = ("url_id", "url", "title", "status", "reason") if brief else tuple(u.keys())
        v = {k: u.get(k) for k in keys}
        if brief:
            v["snippet"] = (u.get("snippet") or "")[:200]
        return v

    @tool("web_search")
    @_aguard
    async def web_search(query: str, page: int = 1, max_results: int = 8) -> str:
        """Search the web for a query you formulate (the user gives topics, not URLs).
        Returns url_id, title, url, snippet and queue status per result; new results are added to
        the persistent research queue (duplicates are merged). Snippets are NOT evidence: fetch
        pages with web_fetch. Repeating the same query+page is served from cache for free.
        Each new query consumes one search call from the budget."""
        q = (query or "").strip()
        if not q:
            raise ToolError("INVALID_QUERY", "query must be non-empty")
        n = max(1, min(int(max_results), MAX_SEARCH_RESULTS))
        page = max(1, int(page))
        nq = norm_query(q)
        cached = store.find_query(tid, nq, provider.name, page)
        if cached:
            store.add_usage(tid, search_cache_hits=1)
            ids = json.loads(cached["result_ids"])
            rows = [store.url(tid, i) for i in ids]
            return _ok("web_search", query=q, page=page, provider=provider.name, cached=True,
                       results=[_url_view(r) for r in rows if r], note="cache hit: no search call consumed")
        lim = ctx.limits
        ok, u = store.try_consume(tid, "search_calls", lim.max_search_calls)
        if not ok:
            raise ToolError("BUDGET_EXHAUSTED", f"search budget used ({u['search_calls']}/{lim.max_search_calls}). "
                            "Work with the existing queue (queue_status) or finish with what you have.")
        try:
            results = await provider.search(q, page, n)
        except (SearchError, Exception) as e:  # noqa: BLE001
            store.event(tid, "search_error", {"query": q, "error": str(e)})
            raise ToolError("SEARCH_FAILED", f"{provider.name}: {e}")
        used = getattr(provider, "last_used", None) or provider.name
        ids, out, new = [], [], 0
        for r in results:
            row, created = store.add_url(tid, url=r.url, norm_url=normalize_url(r.url), title=r.title,
                                         snippet=r.snippet)
            new += created
            if row["url_id"] not in ids:
                ids.append(row["url_id"])
                out.append(dict(_url_view(row), new=created, duplicate_of_existing=not created))
        qid = store.add_query(tid, q, nq, provider.name, page, len(results), new, ids)
        for i in ids:
            r = store.url(tid, i)
            if r and r["query_id"] is None:
                store.update_url(tid, i, query_id=qid)
        ctx.tracer.log("web_search", query=q, page=page, provider=used, results=len(results), new_urls=new)
        return _ok("web_search", query=q, page=page, provider=used, cached=False, results=out,
                   new_urls=new, queue=store.queue_counts(tid),
                   search_calls_used=f"{u['search_calls']}/{lim.max_search_calls}")

    @tool("select_sources")
    def select_sources(url_ids: list[str], reason: str) -> str:
        """Mark discovered queue entries as selected for reading, with the reason (relevance,
        authority, diversity). Selected entries are what web_fetch should read next."""
        return _set_status(url_ids, "selected", reason, "select_sources")

    @tool("reject_sources")
    def reject_sources(url_ids: list[str], reason: str) -> str:
        """Reject queue entries (off-topic, duplicate content, low quality, unreachable) with a
        reason. Rejections are reported as omissions in the final report."""
        return _set_status(url_ids, "rejected", reason, "reject_sources")

    def _set_status(url_ids, status, reason, name):
        if not reason or not reason.strip():
            return _err(name, "REASON_REQUIRED", "Give a reason.")
        changed, missing = [], []
        for i in url_ids or []:
            row = store.url(tid, i)
            if not row:
                missing.append(i)
                continue
            if row["status"] in ("done", "running"):
                continue
            store.update_url(tid, i, status=status, reason=reason[:300])
            changed.append(i)
        return _ok(name, changed=changed, unknown_ids=missing, queue=store.queue_counts(tid))

    @tool("queue_status")
    def queue_status(status: Optional[Literal["discovered", "selected", "running", "done", "error", "rejected"]] = None,
                     offset: int = 0, limit: int = 15) -> str:
        """Show the research queue: counts per status, past queries, and a page of entries
        (optionally filtered by status). Use it to plan which sources to read next."""
        rows = store.q("SELECT * FROM urls WHERE task_id=? " + ("AND status=? " if status else "")
                       + "ORDER BY discovered_at, url_id LIMIT ? OFFSET ?",
                       *([tid] + ([status] if status else []) + [max(1, min(int(limit), 30)), max(0, int(offset))]))
        queries = store.q("SELECT query, provider, page, results, new_urls FROM queries WHERE task_id=? ORDER BY id", tid)
        view = []
        for r in rows:
            v = _url_view(r)
            if r["status"] in ("done", "error"):
                v.update(final_url=r["final_url"], http_status=r["http_status"], document_path=r["document_path"],
                         error=r["error"])
            view.append(v)
        return _ok("queue_status", counts=store.queue_counts(tid), queries=queries[-20:], entries=view)

    @tool("web_fetch")
    @_aguard
    async def web_fetch(url_or_id: str, reason: str = "", force_refresh: bool = False) -> str:
        """Fetch and read a full web page (by queue url_id or by a URL found in search results or
        page links). Follows redirects (each hop counted), retries transient failures with backoff,
        cuts oversized bodies, and stores the text in data/web/ (cataloged, citable by line) plus
        the raw response as an artifact. A page already fetched is served from the saved copy
        (no network request) unless force_refresh=true. Returns an excerpt, document_path,
        line_count and outgoing links; read more with read_lines/search_document."""
        lim = ctx.limits
        key = (url_or_id or "").strip()
        row = store.url(tid, key) if key.startswith("u-") else None
        if row is None:
            if not re.match(r"^https?://", key, re.I):
                raise ToolError("INVALID_URL", "Give a queue url_id (u-...) or an http(s) URL.")
            row, _ = store.add_url(tid, url=key, norm_url=normalize_url(key), title="", snippet="",
                                   depth=1)
        uid = row["url_id"]
        if row["status"] == "done" and row["document_path"] and not force_refresh:
            p = ws.resolve(row["document_path"])
            if p.exists():
                store.add_usage(tid, fetch_cache_hits=1)
                text = p.read_text(encoding="utf-8")
                return _ok("web_fetch", url_id=uid, cached=True, network_requests=0, final_url=row["final_url"],
                           document_path=row["document_path"], document_id=row["document_id"],
                           line_count=len(text.splitlines()), excerpt=text[:EXCERPT_CHARS],
                           note="Served from saved copy; no HTTP request made.")
        if row["status"] == "error" and not force_refresh:
            raise ToolError("ALREADY_FAILED", f"{uid} already failed ({row['error']}); not refetched. Use "
                            "force_refresh=true only with a reason to expect a different outcome.",
                            url_id=uid, http_requests_made=0)
        if row["status"] == "rejected" and not reason:
            raise ToolError("REJECTED_SOURCE", f"{uid} was rejected ({row['reason']}); give a reason to fetch anyway.")
        store.update_url(tid, uid, status="running", reason=reason[:300] or row["reason"],
                         attempts=(row["attempts"] or 0) + 1)

        def consume(retry=False):
            ok, _ = store.try_consume(tid, "http_requests", lim.max_http_requests)
            if ok and retry:
                store.add_usage(tid, http_retries=1)
            return ok

        out = await accounted_fetch(
            row["url"], limits=lim, consume_request=consume,
            add_bytes=lambda n: store.add_usage(tid, download_bytes=n),
            remaining_bytes=lambda: lim.max_download_bytes - store.usage(tid)["download_bytes"])
        if out.redirects:
            store.add_usage(tid, http_redirects=out.redirects)
        ctx.tracer.log("http_fetch", url_id=uid, url=row["url"], final_url=out.final_url, status=out.status,
                       requests=out.requests, retries=out.retries, redirects=out.redirects,
                       bytes=len(out.body), truncated=out.truncated, error=out.error_code, chain=out.chain)
        if not out.ok:
            if out.error_code == "BUDGET_EXHAUSTED":
                store.update_url(tid, uid, status="selected", reason="deferred: " + out.error)
                # The web allowance is a hard limit: stop the run; the queue (selected/discovered) is saved.
                from .context import HarnessStop
                u = store.usage(tid)
                ctx.stop_requested = HarnessStop(
                    "paused", f"budget: web allowance reached (HTTP requests {u['http_requests']}/"
                              f"{lim.max_http_requests}, bytes {u['download_bytes']}/{lim.max_download_bytes}); "
                              f"queue saved: {store.queue_counts(tid)}")
                raise ToolError("BUDGET_EXHAUSTED", out.error + ". The URL stays queued (selected) for a later run.",
                                url_id=uid, http_requests_made=out.requests)
            store.update_url(tid, uid, status="error", http_status=out.status, error=out.error,
                             redirects=out.redirects, final_url=out.final_url)
            raise ToolError(out.error_code or "FETCH_FAILED", out.error or "fetch failed", url_id=uid,
                            http_requests_made=out.requests, retries=out.retries, chain=out.chain[-4:])
        ctype = out.content_type.lower()
        if ctype and not any(t in ctype for t in ("html", "text", "xml", "json")):
            store.update_url(tid, uid, status="error", http_status=out.status, error=f"unsupported {ctype}")
            raise ToolError("UNSUPPORTED_CONTENT", f"Content-Type {ctype} is not text/HTML.", url_id=uid)
        raw_id, _ = ctx.artifacts.save(out.body, "web_raw", {"url": row["url"], "final_url": out.final_url,
                                                             "status": out.status, "truncated": out.truncated},
                                       ext="html" if "html" in ctype else "txt")
        decoded = out.body.decode("utf-8", errors="replace")
        if "html" in ctype or decoded.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
            title, text, links = html_to_text(decoded, out.final_url, lim.max_links_per_page)
        else:
            title, text, links = row["title"] or out.final_url, decoded, []
        host = re.sub(r"[^a-z0-9.]+", "-", (re.sub(r"^https?://", "", out.final_url).split("/")[0]).lower())
        rel = f"data/web/{host}/{_slug(title)}-{uid}.md"
        header = (f"# {title}\n\nSource-URL: {row['url']}\nFinal-URL: {out.final_url}\nHTTP-Status: {out.status}\n"
                  f"Raw-Artifact: {raw_id}\nRaw-SHA256: {sha256_bytes(out.body)}\nTruncated: {str(out.truncated).lower()}\n"
                  "\n---\n\n")  # task-specific provenance (discovering query) lives in the task store, so the
        #                         same response always yields the same file bytes across tasks
        p = ws.resolve(rel)
        p.parent.mkdir(parents=True, exist_ok=True)
        content = header + text + "\n"
        if not p.exists() or p.read_text(encoding="utf-8") != content:
            p.write_text(content, encoding="utf-8")
        entry, _created = ctx.catalog.register_external(p, "web", row["url"], title,
                                                        notes=f"fetched by task {tid}")
        store.update_url(tid, uid, status="done", final_url=out.final_url, http_status=out.status,
                         bytes=len(out.body), truncated=int(out.truncated), redirects=out.redirects,
                         content_hash=entry["content_hash"], raw_artifact_id=raw_id, document_path=rel,
                         document_id=entry["document_id"], title=row["title"] or title, error=None)
        known = []
        for ln in links:
            existing = store.url_by_norm(tid, normalize_url(ln["url"]))
            known.append({"url": ln["url"], "text": ln["text"],
                          "queue": (existing["url_id"] + ":" + existing["status"]) if existing else None})
        n_lines = content.count("\n")
        return _ok("web_fetch", url_id=uid, cached=False, final_url=out.final_url, http_status=out.status,
                   redirects=out.redirects, network_requests=out.requests, retries=out.retries,
                   bytes=len(out.body), truncated_body=out.truncated, title=title, document_path=rel,
                   document_id=entry["document_id"], line_count=n_lines,
                   excerpt=content[:EXCERPT_CHARS], excerpt_is_partial=len(content) > EXCERPT_CHARS,
                   links=known,
                   read_more=f"read_lines('{rel}', 1, 150) / search_document(query, path='{rel}')")

    return [web_search, select_sources, reject_sources, queue_status, web_fetch]
