"""Agent tools for Lab 3: L0/L1/L2 navigation, full-text / grep / vector search on L1 and L2,
exhaustive (no top-k) traversal, evidence and investigation results.

Tool sets per agent (see navsearch/profiles.py):
  main        navigation + search (3 methods x 2 levels) + delegation tools
  deep        navigation + search + cite_evidence + finish_investigation
  exhaustive  navigation + scope_open/scope_next/scope_status + grep_all/fulltext_all
              (no vector tool, no ranking, no k) + record_finding + finish_traversal
Every tool returns JSON; results are sized to the harness cap (CURRENT_RESULT_CAP) and anything
that does not fit is reachable through a cursor - page size bounds one response, never the total.
"""
from __future__ import annotations

import hashlib
import json
from typing import Literal, Optional

from langchain_core.tools import tool

from harness.context import CURRENT_RESULT_CAP, HarnessContext
from harness.task_tools import _norm, locate_quote
from harness.tokens import estimate_text
from organizer.tools import _guard, _ok
from organizer.workspace import ToolError

from .grep import grep_l1, grep_l2
from .levels import Levels

Level = Literal["L1", "L2"]


def _cap(ctx: HarnessContext) -> int:
    return CURRENT_RESULT_CAP.get() or ctx.limits.max_tool_result_tokens


def _lvl(level: str) -> str:
    lv = str(level or "L2").upper()
    if lv not in ("L1", "L2"):
        raise ToolError("INVALID_LEVEL", "level must be 'L1' (document summaries/structure) or 'L2' (source text)")
    return lv


def _fit(items: list, render, budget: int) -> tuple[list, int]:
    """Render items while they fit `budget` tokens (at least one). Returns (rendered, n_used)."""
    out, used = [], 0
    for it in items:
        r = render(it)
        t = estimate_text(json.dumps(r, ensure_ascii=False))
        if out and used + t > budget:
            break
        out.append(r)
        used += t
    return out, len(out)


def _numbered(text: str, start: int) -> str:
    return "\n".join(f"{start + i}: {ln}" for i, ln in enumerate(text.splitlines()))


class NavTools:
    """Shared implementation (one instance per agent run)."""

    def __init__(self, ctx: HarnessContext, index, exhaustive: bool = False):
        self.ctx = ctx
        self.levels = Levels(ctx.workspace, ctx.catalog)
        self.index = index
        self.exhaustive = exhaustive
        self.default_doc_ids: list[str] | None = None   # Lab 4: topic agent searches only its frozen scope

    # accounting / tracing
    def _search_event(self, method, level, args, total, returned, mode, next_cursor=None):
        u = self.ctx.store.add_usage(self.ctx.task_id, search_rounds=1)
        emb = self.index.embedder.take_usage() if self.index and self.index.embedder else {}
        if emb.get("embed_calls"):
            self.ctx.store.add_usage(self.ctx.task_id, embed_calls=emb["embed_calls"], embed_tokens=emb["embed_tokens"])
        self.ctx.tracer.log("search", method=method, level=level, mode=mode, args=args, total=total,
                            returned=returned, next_cursor=bool(next_cursor), round=u.get("search_rounds"))

    def _scope(self, folder, document_ids):
        if isinstance(document_ids, str):
            document_ids = [d.strip() for d in document_ids.split(",") if d.strip()]
        if self.default_doc_ids is not None:
            allowed = set(self.default_doc_ids)
            document_ids = [d for d in (document_ids or self.default_doc_ids) if d in allowed] or self.default_doc_ids
            if folder:
                folder = None   # the frozen scope already fixes the documents
        return folder or None, document_ids or None

    def _mark_visited(self, fragment_ids: list[str]):
        if self.ctx.store.scope_items(self.ctx.task_id):
            self.ctx.store.scope_mark(self.ctx.task_id, fragment_ids, self.ctx.run_no)

    def _record_read(self, f: dict):
        self.ctx.store.add_range(self.ctx.task_id, document_id=f["document_id"], path=f["path"],
                                 content_hash=f["content_hash"], start_line=f["start_line"], end_line=f["end_line"],
                                 start_page=f.get("page_start"), end_page=f.get("page_end"), tool="l2_read")

    # L0 / L1 / L2 navigation
    def l0_list(self, folder=None, cursor=None, page_size=40):
        recs = self.levels.l0_records()
        folders: dict[str, int] = {}
        for r in recs:
            folders[r["folder"]] = folders.get(r["folder"], 0) + 1
        sel = self.levels.scope_docs(folder, None, built_only=False) if folder else recs
        off = int(cursor or 0)
        page_size = max(1, min(int(page_size or 40), 100))
        chunk = sel[off:off + page_size]
        rendered, n = _fit(chunk, lambda r: {k: r[k] for k in ("document_id", "path", "title", "n_sections",
                                                               "n_fragments", "pages", "l1_status")},
                           _cap(self.ctx) - 300)
        nxt = off + n if off + n < len(sel) else None
        return _ok("l0_list", level="L0", folders=folders, scope=folder or "all", total_documents=len(sel),
                   offset=off, returned=n, documents=rendered, next_cursor=str(nxt) if nxt is not None else None,
                   how_to_continue="call l0_list again with cursor=next_cursor" if nxt is not None else None,
                   navigate="l1_open(document_id) for structure/summary")

    def l1_open(self, document_id, section_offset=0):
        entry = self.levels.doc_entry(document_id)
        l1 = self.levels.load_l1(entry["document_id"])
        if not l1:
            raise ToolError("NO_L1", f"Document {entry['document_id']} has no L1 yet (status not_built).")
        secs = l1["sections"][int(section_offset or 0):]

        def r(s):
            fr = s["fragment_ids"]
            return {"section_id": s["section_id"], "title": s["title"], "lines": f"{s['start_line']}-{s['end_line']}",
                    "pages": (f"{s['page_start']}-{s['page_end']}" if s.get("page_start") else None),
                    "summary": s.get("summary") or None,
                    "fragments": (fr if len(fr) <= 3 else [fr[0], f"... {len(fr)} fragments ...", fr[-1]])}
        rendered, n = _fit(secs, r, _cap(self.ctx) - estimate_text(l1["summary"]) - 400)
        off = int(section_offset or 0)
        nxt = off + n if off + n < len(l1["sections"]) else None
        return _ok("l1_open", level="L1", document_id=l1["document_id"], path=l1["path"], folder=l1["folder"],
                   title=l1["title"], description=l1.get("description"), keywords=l1.get("keywords"),
                   summary=l1["summary"], NOTE="L1 summary/structure guides navigation; it is NOT evidence. "
                   "Cite L2 text (l2_read) for conclusions.", n_lines=l1["n_lines"], pages=l1["pages"],
                   n_sections=len(l1["sections"]), n_fragments=l1["n_fragments"], sections=rendered,
                   next_section_offset=nxt, navigate="l2_read(section_id=...) or l2_read(fragment_id=...)")

    def l2_read(self, fragment_id=None, section_id=None, document_id=None, start_line=None, end_line=None,
                neighbors=0, cursor=None):
        if fragment_id:
            doc = fragment_id.split("#", 1)[0]
        elif section_id:
            doc = section_id.split("#", 1)[0]
        elif document_id:
            doc = self.levels.doc_entry(document_id)["document_id"]
        else:
            raise ToolError("MISSING_TARGET", "give fragment_id, section_id, or document_id (+ start_line/end_line)")
        frags = self.levels.load_fragments(doc)
        if not frags:
            raise ToolError("NO_L2", f"No L2 fragments for {doc}.")
        if fragment_id:
            i = next((k for k, f in enumerate(frags) if f["fragment_id"] == fragment_id), None)
            if i is None:
                raise ToolError("UNKNOWN_FRAGMENT", f"{fragment_id} does not exist (see l1_open)")
            nb = max(0, min(int(neighbors or 0), 3))
            sel = frags[max(0, i - nb): i + nb + 1]
        elif section_id:
            sel = [f for f in frags if f["section_id"] == section_id]
            if not sel:
                raise ToolError("UNKNOWN_SECTION", f"{section_id} does not exist (see l1_open)")
        else:
            a = int(start_line or 1)
            b = int(end_line or a + 40)
            sel = [f for f in frags if f["end_line"] >= a and f["start_line"] <= b]
            if not sel:
                raise ToolError("EMPTY_RANGE", f"no text in lines {a}-{b}")
        off = int(cursor or 0)
        rest = sel[off:]

        def r(f):
            return {"fragment_id": f["fragment_id"], "section_id": f["section_id"], "section_title": f["section_title"],
                    "lines": f"{f['start_line']}-{f['end_line']}",
                    "pages": f"{f['page_start']}-{f['page_end']}" if f.get("page_start") else None,
                    "text": _numbered(f["text"], f["start_line"])}
        rendered, n = _fit(rest, r, _cap(self.ctx) - 350)
        shown = rest[:n]
        for f in shown:
            self._record_read(f)
        self._mark_visited([f["fragment_id"] for f in shown])
        nxt = off + n if off + n < len(sel) else None
        first = shown[0]
        return _ok("l2_read", level="L2", document_id=doc, path=first["path"], title=first["title"],
                   fragments=rendered, next_cursor=str(nxt) if nxt is not None else None,
                   prev_fragment=shown[0]["prev_id"], next_fragment=shown[-1]["next_id"],
                   back_to_structure=f"l1_open('{doc}')",
                   cite_as="document_id + fragment_id + lines (e.g. " + f"{doc} {first['fragment_id']} L{first['start_line']}-{first['end_line']})")

    # search (main / deep)
    def fulltext(self, query, level="L2", folder=None, document_ids=None, page_size=8, cursor=None):
        lv = _lvl(level)
        folder, document_ids = self._scope(folder, document_ids)
        ranked = not self.exhaustive
        page_size = max(1, min(int(page_size or 8), 25))
        r = self.index.fulltext(lv, query, folder=folder, document_ids=document_ids, page_size=page_size,
                                cursor=cursor, ranked=ranked)
        hits = [self._hit(h, lv) for h in r["hits"]]
        rendered, n = _fit(hits, lambda x: x, _cap(self.ctx) - 300)
        nxt = r["next_cursor"]
        if n < len(hits):   # did not fit: continue from the last rendered hit
            nxt = self.index.enc(r["hits"][n - 1]["sort"])
        self._search_event("fulltext", lv, {"query": query, "folder": folder, "document_ids": document_ids},
                           r["total"], n, "ranked" if ranked else "all-in-order", nxt)
        return _ok("search_fulltext" if ranked else "fulltext_all", level=lv, method="full-text (BM25)",
                   mode="ranked" if ranked else "every match, reading order (no ranking, no cap)",
                   total_matches=r["total"], returned=n, hits=rendered, next_cursor=nxt,
                   navigate=("l1_open(document_id)" if lv == "L1" else "l2_read(fragment_id=..., neighbors=1)"))

    def _hit(self, h, lv):
        s = h["_source"]
        hl = h.get("highlight", {})
        snippet = " ... ".join(v for vals in hl.values() for v in vals)[:400]
        if lv == "L1":
            return {"document_id": s["document_id"], "path": s["path"], "title": s["title"],
                    "score": round(h["_score"], 3) if h.get("_score") else None,
                    "match": snippet or s.get("summary", "")[:200], "read": f"l1_open('{s['document_id']}')"}
        return {"fragment_id": s["fragment_id"], "document_id": s["document_id"], "path": s["path"],
                "section": s["section_title"], "lines": f"{s['start_line']}-{s['end_line']}",
                "pages": f"{s['page_start']}-{s['page_end']}" if s.get("page_start") else None,
                "score": round(h["_score"], 3) if h.get("_score") else None,
                "match": snippet or s["text"][:200]}

    def grep(self, pattern, level="L2", folder=None, document_ids=None, regex=False, case_sensitive=False,
             cursor=None):
        lv = _lvl(level)
        folder, document_ids = self._scope(folder, document_ids)
        docs = self.levels.scope_docs(folder, document_ids)
        if self.exhaustive and not (folder or document_ids):
            docs = self._fixed_scope_docs() or docs
        res = (grep_l2 if lv == "L2" else grep_l1)(self.levels, docs, pattern, bool(regex), bool(case_sensitive))
        off = int(cursor or 0)
        rendered, n = _fit(res[off:], lambda x: x, _cap(self.ctx) - 300)
        nxt = str(off + n) if off + n < len(res) else None
        self._search_event("grep", lv, {"pattern": pattern, "regex": bool(regex), "folder": folder,
                                        "document_ids": document_ids, "documents_scanned": len(docs)},
                           len(res), n, "all-in-order", nxt)
        hint = None
        if not res and not regex and any(ch in pattern for ch in "|*+?[]()^$\\"):
            hint = ("0 matches for the LITERAL pattern; it contains regex characters - call again with regex=true "
                    "(e.g. 'a|b' for alternatives) or search each literal separately")
        return _ok("grep_all" if self.exhaustive else "search_grep", level=lv,
                   method="grep (" + ("regex" if regex else "literal substring") + (", case-sensitive" if case_sensitive else ", case-insensitive") + ")",
                   documents_scanned=len(docs), total_matches=len(res), offset=off, returned=n, matches=rendered,
                   next_cursor=nxt, hint=hint,
                   navigate=("l2_read(fragment_id=...)" if lv == "L2" else "l1_open(document_id)"))

    def vector(self, query, level="L2", folder=None, document_ids=None, k=8):
        if self.exhaustive:
            raise ToolError("DISABLED", "vector search (top-k) is disabled for exhaustive traversal")
        lv = _lvl(level)
        folder, document_ids = self._scope(folder, document_ids)
        k = max(1, min(int(k or 8), 20))
        r = self.index.vector(lv, query, folder=folder, document_ids=document_ids, k=k)
        hits = [self._hit(h, lv) for h in r["hits"]]
        rendered, n = _fit(hits, lambda x: x, _cap(self.ctx) - 300)
        self._search_event("vector", lv, {"query": query, "folder": folder, "document_ids": document_ids, "k": k},
                           None, n, f"top-{k} nearest (cosine)")
        return _ok("search_vector", level=lv, method=f"vector kNN (cosine, {self.index.cfg.embed_model})",
                   k=k, returned=n, hits=rendered,
                   note="top-k semantic neighbours: good for paraphrases, NOT a complete list",
                   navigate=("l1_open(document_id)" if lv == "L1" else "l2_read(fragment_id=..., neighbors=1)"))

    # evidence
    def cite(self, fragment_id, quote, claim, kind="fact"):
        f = self.levels.fragment(fragment_id)
        if not f:
            raise ToolError("UNKNOWN_FRAGMENT", f"{fragment_id} does not exist")
        lines = f["text"].splitlines()
        found = locate_quote(lines, quote, 1, len(lines))
        if not found:
            raise ToolError("QUOTE_NOT_FOUND", f"The quote is not in {fragment_id} (lines {f['start_line']}-"
                            f"{f['end_line']}). Quote one contiguous sentence exactly; read the fragment with l2_read.")
        a, b = f["start_line"] + found[0] - 1, f["start_line"] + found[1] - 1
        key = "ev:" + hashlib.sha256(f"{fragment_id}|{a}|{b}|{_norm(quote)}".encode()).hexdigest()[:16]
        ev, created = self.ctx.store.add_evidence(
            self.ctx.task_id, kind=kind, claim=claim, source_path=f["path"], document_id=f["document_id"],
            content_hash=f["content_hash"], url=None, page=f.get("page_start"), start_line=a, end_line=b,
            quote=quote.strip()[:600], pinned=True, op_key=key, fragment_id=fragment_id)
        return {"evidence_id": ev["evidence_id"], "created": created, "document_id": f["document_id"],
                "fragment_id": fragment_id, "lines": f"{a}-{b}", "page": f.get("page_start"), "path": f["path"]}

    # exhaustive scope
    def _fixed_scope_docs(self):
        items = self.ctx.store.scope_items(self.ctx.task_id)
        if not items:
            return []
        ids = sorted({i["document_id"] for i in items})
        return self.levels.scope_docs(None, ids)

    def scope_open(self, folder=None, document_ids=None):
        folder, document_ids = self._scope(folder, document_ids)
        meta = self.ctx.task()["meta"] or {}
        if self.ctx.store.scope_items(self.ctx.task_id):
            if meta.get("scope") and meta["scope"] != {"folder": folder, "document_ids": document_ids}:
                raise ToolError("SCOPE_FIXED", f"scope already fixed as {meta['scope']}; it cannot change "
                                "during the traversal (resume continues it)")
        docs = self.levels.scope_docs(folder, document_ids)
        if not docs:
            raise ToolError("EMPTY_SCOPE", "no built documents match; check l0_list folders")
        items = [f for d in docs for f in self.levels.load_fragments(d["document_id"])]
        n = self.ctx.store.scope_init(self.ctx.task_id, items)
        self.ctx.store.set_meta(self.ctx.task_id, scope={"folder": folder, "document_ids": document_ids})
        self.ctx.tracer.log("scope_open", folder=folder, document_ids=document_ids, documents=len(docs), fragments=n)
        return _ok("scope_open", scope={"folder": folder, "document_ids": document_ids},
                   documents=[{"document_id": d["document_id"], "path": d["path"], "n_fragments": d["n_fragments"]}
                              for d in docs], total_fragments=n, total_tokens=sum(f["tokens"] for f in items),
                   progress=self.ctx.store.scope_counts(self.ctx.task_id),
                   next="call scope_next repeatedly; it returns the full text of unvisited fragments in order")

    def scope_next(self):
        pend = self.ctx.store.scope_items(self.ctx.task_id, "pending")
        if not self.ctx.store.scope_items(self.ctx.task_id):
            raise ToolError("NO_SCOPE", "call scope_open first")
        if not pend:
            return _ok("scope_next", fragments=[], progress=self.ctx.store.scope_counts(self.ctx.task_id),
                       done=True, next="every fragment in scope has been read")
        frags = []
        for it in pend:
            f = self.levels.fragment(it["fragment_id"])
            frags.append(f)

        def r(f):
            return {"fragment_id": f["fragment_id"], "document_id": f["document_id"], "path": f["path"],
                    "section": f["section_title"], "lines": f"{f['start_line']}-{f['end_line']}",
                    "pages": f"{f['page_start']}-{f['page_end']}" if f.get("page_start") else None,
                    "text": _numbered(f["text"], f["start_line"])}
        rendered, n = _fit(frags, r, _cap(self.ctx) - 300)
        shown = frags[:n]
        for f in shown:
            self._record_read(f)
        self.ctx.store.scope_mark(self.ctx.task_id, [f["fragment_id"] for f in shown], self.ctx.run_no)
        prog = self.ctx.store.scope_counts(self.ctx.task_id)
        self.ctx.tracer.log("scope_next", fragments=[f["fragment_id"] for f in shown], progress=prog)
        return _ok("scope_next", fragments=rendered, progress=prog, done=prog["pending"] == 0,
                   next=("record every relevant mention with record_finding, then call scope_next again"
                         if prog["pending"] else "all fragments read: run grep_all checks if useful, then finish_traversal"))

    def scope_status(self, cursor=None):
        items = self.ctx.store.scope_items(self.ctx.task_id)
        if not items:
            raise ToolError("NO_SCOPE", "call scope_open first")
        per = {}
        for it in items:
            d = per.setdefault(it["document_id"], {"document_id": it["document_id"], "path": it["path"],
                                                   "fragments": 0, "visited": 0, "unvisited_lines": []})
            d["fragments"] += 1
            if it["status"] == "visited":
                d["visited"] += 1
            else:
                d["unvisited_lines"].append(f"{it['start_line']}-{it['end_line']}")
        docs = list(per.values())
        off = int(cursor or 0)
        rendered, n = _fit(docs[off:], lambda d: {**d, "unvisited_lines": d["unvisited_lines"][:6]},
                           _cap(self.ctx) - 400)
        return _ok("scope_status", progress=self.ctx.store.scope_counts(self.ctx.task_id), documents=rendered,
                   traversals=[{"tool": t["tool"], "args": t["args"], "total": t["total"], "pages_read": t["pages_read"],
                                "done": bool(t["done"])} for t in self.ctx.store.traversals(self.ctx.task_id)],
                   findings=len(self.ctx.store.evidence(self.ctx.task_id)),
                   next_cursor=str(off + n) if off + n < len(docs) else None)

    def traverse(self, tool_name, args, page_fn, cursor):
        """Register a grep_all/fulltext_all traversal page in the durable registry."""
        tid = hashlib.sha256(json.dumps([tool_name, args], sort_keys=True).encode()).hexdigest()[:10]
        out = json.loads(page_fn())
        if out.get("ok"):
            nxt = out.get("next_cursor")
            self.ctx.store.traversal_upsert(self.ctx.task_id, tid, tool_name, args,
                                            out.get("total_matches"), out.get("returned", 0), nxt, nxt is None)
            t = self.ctx.store.traversal(self.ctx.task_id, tid)
            out["traversal"] = {"id": tid, "pages_read": t["pages_read"], "items_read": t["items_read"],
                                "complete": bool(t["done"])}
            if nxt:
                out["must_continue"] = "more matches exist: call again with cursor=next_cursor (all pages must be read)"
        return json.dumps(out, ensure_ascii=False)


# LangChain tool builders
def nav_tools(nt: NavTools) -> list:
    @tool("l0_list")
    @_guard
    def l0_list(folder: Optional[str] = None, cursor: Optional[str] = None, page_size: int = 40) -> str:
        """L0 (entire corpus): folders with document counts and a COMPLETE paginated list of documents
        (document_id, path, title, sections, fragments, pages). folder limits the listing (e.g.
        'storage'). Keep calling with cursor=next_cursor until it is null to enumerate everything."""
        return nt.l0_list(folder, cursor, page_size)

    @tool("l1_open")
    @_guard
    def l1_open(document_id: str, section_offset: int = 0) -> str:
        """L1 (one document): title, description, summary and the table of contents - every section
        with its line/page range and L2 fragment ids. The summary guides reading; it is not evidence."""
        return nt.l1_open(document_id, section_offset)

    @tool("l2_read")
    @_guard
    def l2_read(fragment_id: Optional[str] = None, section_id: Optional[str] = None,
                document_id: Optional[str] = None, start_line: Optional[int] = None, end_line: Optional[int] = None,
                neighbors: int = 0, cursor: Optional[str] = None) -> str:
        """L2 (source text): read the exact text of a fragment (optionally with up to 3 neighbouring
        fragments on each side), of a whole section, or of a line range of a document. Lines are
        numbered as in the original file; cite document_id + fragment_id + lines."""
        return nt.l2_read(fragment_id, section_id, document_id, start_line, end_line, neighbors, cursor)
    return [l0_list, l1_open, l2_read]


def search_tools(nt: NavTools) -> list:
    @tool("search_fulltext")
    @_guard
    def search_fulltext(query: str, level: Level = "L2", folder: Optional[str] = None,
                        document_ids: Optional[list[str]] = None, page_size: int = 8,
                        cursor: Optional[str] = None) -> str:
        """Full-text (BM25, Elasticsearch) search, best matches first. level='L1' searches titles,
        summaries and structure; level='L2' searches the original fragment text. Optional scope:
        folder and/or document_ids. total_matches is exact; use cursor=next_cursor for more."""
        return nt.fulltext(query, level, folder, document_ids, page_size, cursor)

    @tool("search_grep")
    @_guard
    def search_grep(pattern: str, level: Level = "L2", folder: Optional[str] = None,
                    document_ids: Optional[list[str]] = None, regex: bool = False, case_sensitive: bool = False,
                    cursor: Optional[str] = None) -> str:
        """grep: literal substring (or regex=true) match, not ranked. level='L2' scans the original
        source files and returns document_id, line, page and fragment_id of each matching line;
        level='L1' scans summaries/structure. Best for exact codes, identifiers and phrases."""
        return nt.grep(pattern, level, folder, document_ids, regex, case_sensitive, cursor)

    @tool("search_vector")
    @_guard
    def search_vector(query: str, level: Level = "L2", folder: Optional[str] = None,
                      document_ids: Optional[list[str]] = None, k: int = 8) -> str:
        """Vector (semantic) search: k nearest neighbours by embedding similarity. level='L1' compares
        with document summary/structure embeddings, level='L2' with fragment embeddings. Use for
        paraphrased questions; it returns the top-k only."""
        return nt.vector(query, level, folder, document_ids, k)
    return [search_fulltext, search_grep, search_vector]


def cite_tool(nt: NavTools):
    @tool("cite_evidence")
    @_guard
    def cite_evidence(fragment_id: str, quote: str, claim: str,
                      kind: Literal["fact", "limitation", "comparison", "definition", "other"] = "fact") -> str:
        """Save evidence: a claim supported by an exact quote (one contiguous sentence) from an L2
        fragment you have read. Verified against the fragment text; returns evidence_id with
        document_id, fragment_id and line range. Idempotent."""
        return _ok("cite_evidence", **nt.cite(fragment_id, quote, claim, kind))
    return cite_evidence


def exhaustive_tools(nt: NavTools) -> list:
    @tool("scope_open")
    @_guard
    def scope_open(folder: Optional[str] = None, document_ids: Optional[list[str]] = None) -> str:
        """Fix the finite traversal scope from L0 (a folder such as 'storage' and/or document ids).
        Registers EVERY L2 fragment of every document in scope in a durable visited registry."""
        return nt.scope_open(folder, document_ids)

    @tool("scope_next")
    @_guard
    def scope_next() -> str:
        """Return the full text of the next unvisited fragments in scope (reading order, as many
        whole fragments as fit) and mark them visited. Repeat until done=true."""
        return nt.scope_next()

    @tool("scope_status")
    @_guard
    def scope_status(cursor: Optional[str] = None) -> str:
        """Coverage: visited / pending fragments per document, unvisited line ranges, traversals."""
        return nt.scope_status(cursor)

    @tool("grep_all")
    @_guard
    def grep_all(pattern: str, level: Level = "L2", regex: bool = False, case_sensitive: bool = False,
                 cursor: Optional[str] = None) -> str:
        """grep over the WHOLE fixed scope with no result cap: every matching line, in path/line order.
        Call again with cursor=next_cursor until it is null - every page must be read."""
        args = {"pattern": pattern, "level": level, "regex": regex, "case_sensitive": case_sensitive}
        return nt.traverse("grep_all", args, lambda: nt.grep(pattern, level, None, None, regex, case_sensitive,
                                                             cursor), cursor)

    @tool("fulltext_all")
    @_guard
    def fulltext_all(query: str, level: Level = "L2", cursor: Optional[str] = None) -> str:
        """Full-text match over the fixed scope WITHOUT ranking or top-k: every matching record in
        reading order (exact total). Call again with cursor=next_cursor until it is null."""
        ids = sorted({i["document_id"] for i in nt.ctx.store.scope_items(nt.ctx.task_id)}) or None
        args = {"query": query, "level": level}
        return nt.traverse("fulltext_all", args, lambda: nt.fulltext(query, level, None, ids, 10, cursor), cursor)

    @tool("record_finding")
    @_guard
    def record_finding(fragment_id: str, quote: str, finding: str,
                       kind: Literal["limitation", "mention", "fact", "other"] = "mention") -> str:
        """Record one finding from a fragment you read: an exact quote (one contiguous sentence) and a
        short statement. Verified against the L2 text; duplicates are ignored."""
        return _ok("record_finding", **nt.cite(fragment_id, quote, finding, kind),
                   findings_total=len(nt.ctx.store.evidence(nt.ctx.task_id)))
    return [scope_open, scope_next, scope_status, grep_all, fulltext_all, record_finding]
