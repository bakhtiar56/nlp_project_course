"""Task tools: evidence with verified quotes, plan/progress, incremental overview, artifacts,
status and completion. All writes are idempotent (operation keys / content hashes)."""
from __future__ import annotations

import re
from typing import Literal, Optional, Union

from langchain_core.tools import tool

from organizer.tools import _guard, _ok
from organizer.workspace import ToolError, file_hash, read_text_utf8

from .context import CURRENT_RESULT_CAP, HarnessContext
from .doc_tools import load_index
from .report import write_overview, write_report
from .store import short_hash

EvidenceKind = Literal["fact", "approach", "limitation", "disputed", "constraint", "key_fact"]


_TRANS = str.maketrans({"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-", "—": "-",
                        "*": " ", "_": " ", "`": " ", "#": " ", ">": " ", "|": " "})


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").translate(_TRANS)).strip().lower()


def locate_quote(lines: list[str], quote: str, s: int, e: int) -> tuple[int, int] | None:
    """Find the quote (segments separated by '...' must appear in order) in lines s..e (+-3 lines
    tolerance), else anywhere in the document. Returns the matching (start, end) lines or None."""
    segs = [_norm(x) for x in re.split(r"\.\.\.|…", quote) if len(_norm(x)) >= 4]
    if not segs or sum(len(x) for x in segs) < 8:
        return None

    def find(a: int, b: int):
        a, b = max(1, a), min(len(lines), b)
        joined, starts = "", []
        for i in range(a, b + 1):
            starts.append(len(joined))
            joined += _norm(lines[i - 1]) + " "
        pos, first, last = 0, None, None
        for seg in segs:
            k = joined.find(seg, pos)
            if k < 0:
                return None
            first = k if first is None else first
            last, pos = k + len(seg), k + len(seg)

        def line_at(off):
            idx = max(j for j, st in enumerate(starts) if st <= off)
            return a + idx
        return line_at(first), line_at(max(first, last - 1))

    return find(s - 3, e + 3) or find(1, len(lines))


def build_task_tools(ctx: HarnessContext):
    store, tid, ws = ctx.store, ctx.task_id, ctx.workspace

    @tool("record_evidence")
    @_guard
    def record_evidence(claim: str, source_path: str, start_line: int, end_line: int, quote: str,
                        kind: EvidenceKind = "fact", pinned: bool = False) -> str:
        """Save one piece of evidence: a claim plus a short exact quote (one sentence or phrase,
        copied verbatim; '...' may skip text) from source_path lines start_line..end_line (max 40
        lines). The harness verifies the quote occurs in the document (correcting the line range
        if it is elsewhere), adds document_id, content_hash and page, and de-duplicates (same
        source, lines and claim -> same evidence_id). pinned=true for key facts that must survive
        compaction. For web pages use the data/web/... document_path returned by web_fetch."""
        p = ws.resolve(source_path)
        if not p.exists() or p.is_dir():
            raise ToolError("NOT_FOUND", f"No such file: {source_path}")
        text = read_text_utf8(p)
        lines = text.splitlines()
        s, e = int(start_line), int(end_line)
        if e < s or e - s > 40:
            raise ToolError("INVALID_RANGE", "need start <= end and at most 40 lines")
        found = locate_quote(lines, quote, s, e)
        if not found:
            qw = set(_norm(quote).split())
            win = range(max(1, s - 3), min(len(lines), e + 3) + 1)
            best = max(win, key=lambda i: len(qw & set(_norm(lines[i - 1]).split())), default=None)
            raise ToolError("QUOTE_NOT_FOUND", "The quote does not occur in this document (compared after "
                            "normalizing whitespace, case and markdown). Quote ONE contiguous sentence or "
                            "phrase exactly as written (use '...' only to skip text between parts).",
                            closest_line=({"line": best, "text": lines[best - 1][:240]} if best else None))
        corrected = found != (s, e) and not (s <= found[0] and found[1] <= e)
        if corrected:
            s, e = found
        elif not (1 <= s and e <= len(lines)):
            s, e = found
        rel = ws.rel(p)
        entry = ctx.catalog.find(rel) or {}
        _, pol, _ = load_index(p)
        url = None
        if rel.startswith("data/web/"):
            r = store.q1("SELECT url FROM urls WHERE task_id=? AND document_path=?", tid, rel)
            url = r["url"] if r else None
        # Same source lines + same quote = same evidence, however the claim is worded.
        op_key = "ev:" + short_hash(entry.get("document_id") or rel, s, e, _norm(quote))
        ev, created = store.add_evidence(tid, kind=kind, claim=claim.strip()[:600], source_path=rel,
                                         document_id=entry.get("document_id"), content_hash=file_hash(p),
                                         url=url, page=pol[s - 1], start_line=s, end_line=e,
                                         quote=quote.strip()[:600], pinned=pinned, op_key=op_key)
        return _ok("record_evidence", evidence_id=ev["evidence_id"], created=created, page=ev["page"],
                   lines=[ev["start_line"], ev["end_line"]], lines_corrected=corrected,
                   document_id=ev["document_id"], total_evidence=len(store.evidence(tid)),
                   note=None if created else "already recorded (idempotent): no duplicate created")

    @tool("list_evidence")
    @_guard
    def list_evidence(kind: Optional[EvidenceKind] = None, offset: int = 0, limit: int = 25,
                      brief: bool = True) -> str:
        """Evidence inventory. brief=true (default): counts by kind, labels (K1, H-17 ...) and pages
        already covered per document plus one short line per record (id, kind, page, claim start).
        brief=false: full records (id, kind, claim, source, page, lines). Filter by kind; page with offset."""
        ev = [e for e in store.evidence(tid) if not kind or e["kind"] == kind]
        off, lim = max(0, int(offset)), max(1, min(int(limit), 40 if not brief else 80))
        kinds, pages = {}, {}
        for e in ev:
            kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
            if e["page"]:
                pages.setdefault(e["source_path"].split("/")[-1], set()).add(e["page"])
        labels = sorted(set(re.findall(r"(?:K[0-9]+|[HV]-[0-9]+)", " ".join(e["claim"] for e in ev))))
        if brief:
            rows = [f"{e['evidence_id']} {e['kind']} p{e['page'] or '-'} {e['claim'][:70]}" for e in ev[off:off + lim]]
        else:
            rows = [{k: e[k] for k in ("evidence_id", "kind", "claim", "source_path", "url", "page", "start_line",
                                       "end_line", "pinned")} for e in ev[off:off + lim]]
        return _ok("list_evidence", total=len(ev), by_kind=kinds, labels=labels,
                   pages_covered={k: sorted(v) for k, v in pages.items()}, offset=off, evidence=rows,
                   sections=[x["section_id"] for x in store.sections(tid)])

    @tool("update_progress")
    @_guard
    def update_progress(plan: Optional[list] = None, notes: Optional[Union[str, list]] = None,
                        open_questions: Optional[Union[list, str]] = None) -> str:
        """Persist the plan and progress so work survives compaction and restarts.
        plan: list of {"step": str, "status": "todo"|"doing"|"done"|"skipped"}. notes: short
        progress note (what is done, what is next). open_questions: unresolved points."""
        if isinstance(notes, list):
            notes = "; ".join(map(str, notes))
        if isinstance(open_questions, str):
            open_questions = [open_questions]
        if plan is not None:
            clean = [{"step": str(p.get("step") or p.get("description") or p.get("task") or p)[:200],
                      "status": str(p.get("status", "todo"))} if isinstance(p, dict) else
                     {"step": str(p)[:200], "status": "todo"} for p in plan][:25]
            store.set_plan(tid, clean)
        prog = dict(ctx.task()["progress"] or {})
        if notes is not None:
            prog["notes"] = notes[:1500]
        if open_questions is not None:
            prog["open_questions"] = [str(q)[:300] for q in open_questions][:15]
        store.set_progress(tid, prog)
        return _ok("update_progress", plan=ctx.task()["plan"], progress=prog)

    @tool("write_section")
    @_guard
    def write_section(section_id: str, title: str, markdown: str) -> str:
        """Create or replace one section of the incremental overview (reports/<task>/overview.md).
        Cite evidence ids (E001) and sources. Same content again = no new version (idempotent).
        Max 6000 characters per section."""
        sid = re.sub(r"[^a-z0-9_-]+", "-", section_id.lower()).strip("-")
        if not sid:
            raise ToolError("INVALID_ID", "section_id required")
        if len(markdown) > 6000:
            raise ToolError("TOO_LARGE", "section exceeds 6000 characters; split it")
        sec, change = store.upsert_section(tid, sid, title.strip()[:150], markdown)
        path = write_overview(store, ws.root, tid)
        return _ok("write_section", section_id=sid, version=sec["version"], change=change, overview_path=path,
                   sections=[s["section_id"] for s in store.sections(tid)])

    @tool("read_artifact")
    @_guard
    def read_artifact(artifact_id: str, start_line: int = 1, end_line: int = 80) -> str:
        """Read lines of a saved artifact (offloaded tool output, archived history, raw page).
        Max 120 lines / ~7000 chars per call."""
        try:
            cap = CURRENT_RESULT_CAP.get() or ctx.limits.max_tool_result_tokens
            budget = max(250, min(cap, ctx.limits.max_tool_result_tokens) - 300)
            return _ok("read_artifact", **ctx.artifacts.read_lines(artifact_id, start_line, end_line, budget))
        except KeyError:
            raise ToolError("NOT_FOUND", f"No artifact {artifact_id} for this task.")

    @tool("grep_artifact")
    @_guard
    def grep_artifact(artifact_id: str, pattern: str, max_hits: int = 20) -> str:
        """Find lines containing pattern (case-insensitive literal) in a saved artifact."""
        try:
            return _ok("grep_artifact", **ctx.artifacts.grep(artifact_id, pattern, max(1, min(int(max_hits), 40))))
        except KeyError:
            raise ToolError("NOT_FOUND", f"No artifact {artifact_id} for this task.")

    @tool("task_status")
    @_guard
    def task_status() -> str:
        """Current task contract, plan, progress, coverage, queue counts and remaining budget."""
        from .guards import budget_snapshot
        t = ctx.task()
        return _ok("task_status", task_id=tid, status=t["status"], goal=t["goal"], constraints=t["constraints"],
                   plan=t["plan"], progress=t["progress"], coverage=store.coverage(tid)[:10],
                   evidence=len(store.evidence(tid)), sections=[s["section_id"] for s in store.sections(tid)],
                   queue=store.queue_counts(tid), budget=budget_snapshot(ctx))

    @tool("complete_task")
    @_guard
    def complete_task(final_note: str) -> str:
        """Mark the task completed. The harness first checks the completion criteria (evidence
        count, overview sections, sources read for web tasks); if any is unmet nothing changes
        and the missing items are returned. On success the final report is written."""
        t, lim = ctx.task(), ctx.limits
        missing = []
        ev = store.evidence(tid)
        if len(ev) < lim.min_evidence:
            missing.append(f"evidence records {len(ev)} < min_evidence {lim.min_evidence}")
        if not store.sections(tid):
            missing.append("no overview section written (write_section)")
        done = store.queue_counts(tid).get("done", 0)
        if done < lim.min_sources_read:
            missing.append(f"sources read {done} < min_sources_read {lim.min_sources_read}")
        if t["kind"] == "web" and not any(e["url"] for e in ev):
            missing.append("no evidence from fetched web pages")
        if missing:
            store.event(tid, "completion_rejected", {"missing": missing})
            raise ToolError("CRITERIA_NOT_MET", "Task not completed: " + "; ".join(missing))
        prog = dict(t["progress"] or {})
        prog["final_note"] = final_note[:2000]
        store.set_progress(tid, prog)
        store.set_status(tid, "completed", "completion criteria met")
        path = write_report(store, ws.root, tid, "final")
        return _ok("complete_task", status="completed", final_report=path,
                   note="Task completed. Give the user a short final answer and stop calling tools.")

    return [record_evidence, list_evidence, update_progress, write_section, read_artifact, grep_artifact,
            task_status, complete_task]


__all__ = ["build_task_tools", "file_hash"]
