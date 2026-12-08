"""Harness profile "topics": the agent of the periodic corpus topic analysis (Lab 4, task 2).

The scope is frozen BEFORE the agent starts (activity freeze_scope): one registry row per L0
document (generated reports excluded). The agent reads the L1 of every scoped document through
topic_scope_next (durable visited registry, like Lab 3 exhaustive), groups documents into topics,
merges close topics, and confirms each topic with exact L2 quotes (record_topic verifies them).
finish_topics is refused until every scoped document's L1 was read and every document is assigned
to a topic or explicitly listed as unassigned with a reason. On a budget stop the runner stores a
PARTIAL result (unread documents listed) - the report is then labelled partial.
"""
from __future__ import annotations

import json
import re
from typing import Optional

from langchain_core.tools import tool

from harness.context import HarnessContext
from harness.profiles import Profile, register
from harness.report import write_report
from navsearch.profiles import _budget, _finish, evidence_refs, make_index
from navsearch.tools import NavTools, _fit, _cap, nav_tools, search_tools
from organizer.tools import _guard, _ok
from organizer.workspace import ToolError

TOPIC_PREFIX = "topic:"


def scope_doc_ids(ctx) -> list[str]:
    return [i["document_id"] for i in ctx.store.scope_items(ctx.task_id)]


def topics(ctx) -> list[dict]:
    out = []
    for s in ctx.store.sections(ctx.task_id):
        if s["section_id"].startswith(TOPIC_PREFIX):
            body = json.loads(s["markdown"])
            out.append({"topic_id": s["section_id"][len(TOPIC_PREFIX):], "name": s["title"], **body})
    return out


def assignment(ctx) -> tuple[set, list]:
    assigned = {d for t in topics(ctx) for d in t["document_ids"]}
    unassigned = [d for d in scope_doc_ids(ctx) if d not in assigned]
    return assigned, unassigned


def topics_missing(ctx, finishing=False, declared_unassigned=None) -> list[str]:
    c = ctx.store.scope_counts(ctx.task_id)
    out = []
    if not c["total"]:
        out.append("scope not frozen")
    elif c["pending"]:
        out.append(f"L1 of {c['pending']}/{c['total']} documents not read (topic_scope_next)")
    if len(topics(ctx)) < 2:
        out.append(f"{len(topics(ctx))} topics recorded (need >= 2)")
    _, un = assignment(ctx)
    un = [d for d in un if d not in set(declared_unassigned or [])]
    if un:
        out.append(f"{len(un)} documents not assigned to any topic: {un[:8]}")
    if not finishing and not out:
        out.append("call finish_topics")
    return out


def topics_tools(ctx, settings, skills, mcp_tools):
    nt = NavTools(ctx, make_index(ctx))
    nt.default_doc_ids = scope_doc_ids(ctx)          # searches never see generated reports

    @tool("topic_scope_next")
    @_guard
    def topic_scope_next() -> str:
        """Return the L1 records (title, path, summary, section titles with ids) of the next unread
        documents of the frozen scope and mark them read. Repeat until done=true."""
        pend = ctx.store.scope_items(ctx.task_id, "pending")
        if not pend:
            return _ok("topic_scope_next", documents=[], done=True, progress=ctx.store.scope_counts(ctx.task_id))

        def r(it):
            l1 = nt.levels.load_l1(it["document_id"]) or {}
            return {"document_id": it["document_id"], "path": it["path"], "title": l1.get("title"),
                    "summary": l1.get("summary"), "keywords": l1.get("keywords"),
                    "sections": [f"{s['section_id']} {s['title']}" for s in l1.get("sections", [])][:14]}
        rendered, n = _fit(pend, r, _cap(ctx) - 300)
        ctx.store.scope_mark(ctx.task_id, [it["fragment_id"] for it in pend[:n]], ctx.run_no)
        prog = ctx.store.scope_counts(ctx.task_id)
        ctx.tracer.log("topic_scope_next", documents=[it["document_id"] for it in pend[:n]], progress=prog)
        return _ok("topic_scope_next", documents=rendered, progress=prog, done=prog["pending"] == 0,
                   note="L1 summaries guide grouping; confirm each topic with L2 quotes (l2_read / search_* "
                        "then record_topic evidence)")

    @tool("record_topic")
    @_guard
    def record_topic(topic_id: str, name: str, description: str, document_ids: list[str],
                     evidence: Optional[list[dict]] = None) -> str:
        """Create or update (same topic_id) a topic: short slug id, name, 1-3 sentence description,
        ALL scoped document_ids that belong to it, and evidence = [{"fragment_id", "quote"}] with exact
        sentences from L2 fragments you read. Re-recording a topic replaces its document list (use it
        to merge topics; remove_topic deletes one)."""
        slug = re.sub(r"[^a-z0-9-]+", "-", topic_id.lower()).strip("-")[:40]
        if not slug or not name.strip():
            raise ToolError("INVALID_TOPIC", "topic_id and name are required")
        scope = set(scope_doc_ids(ctx))
        bad = [d for d in document_ids if d not in scope]
        if bad:
            raise ToolError("OUT_OF_SCOPE", f"not in the frozen scope: {bad[:5]}")
        ev_ids, errors = [], []
        for e in evidence or []:
            try:
                fid = e["fragment_id"]
                if fid.split("#")[0] not in scope:
                    raise ToolError("OUT_OF_SCOPE", f"{fid} is outside the scope")
                ev_ids.append(nt.cite(fid, e["quote"], f"topic {slug}", "topic")["evidence_id"])
            except ToolError as exc:
                errors.append({"fragment_id": e.get("fragment_id"), "error": exc.code, "message": exc.message[:160]})
            except (KeyError, TypeError):
                errors.append({"item": str(e)[:80], "error": "INVALID_EVIDENCE"})
        prev = next((t for t in topics(ctx) if t["topic_id"] == slug), None)
        ev_all = sorted(set(ev_ids) | set((prev or {}).get("evidence_ids", [])))
        body = {"description": description.strip(), "document_ids": sorted(set(document_ids)), "evidence_ids": ev_all}
        ctx.store.upsert_section(ctx.task_id, TOPIC_PREFIX + slug, name.strip()[:120], json.dumps(body))
        _, un = assignment(ctx)
        return _ok("record_topic", topic_id=slug, documents=len(body["document_ids"]), evidence=len(ev_all),
                   evidence_errors=errors or None, topics_total=len(topics(ctx)),
                   unassigned_documents=len(un))

    @tool("remove_topic")
    @_guard
    def remove_topic(topic_id: str) -> str:
        """Delete a topic (after merging its documents into another one)."""
        with ctx.store.tx() as c:
            c.execute("DELETE FROM sections WHERE task_id=? AND section_id=?", (ctx.task_id, TOPIC_PREFIX + topic_id))
        return _ok("remove_topic", topic_id=topic_id, topics_total=len(topics(ctx)))

    @tool("list_topics")
    @_guard
    def list_topics() -> str:
        """Current topics with document counts, evidence counts and the still unassigned documents."""
        _, un = assignment(ctx)
        return _ok("list_topics", topics=[{"topic_id": t["topic_id"], "name": t["name"], "documents": t["document_ids"],
                                           "evidence": len(t["evidence_ids"])} for t in topics(ctx)],
                   unassigned=un, progress=ctx.store.scope_counts(ctx.task_id))

    @tool("finish_topics")
    @_guard
    def finish_topics(summary: str, unassigned: Optional[list[dict]] = None) -> str:
        """Finish the analysis. Refused until every scoped document's L1 was read and every document is
        in a topic or listed in unassigned=[{"document_id", "reason"}]. summary: 2-4 sentences."""
        declared = [u.get("document_id") for u in (unassigned or []) if isinstance(u, dict)]
        miss = topics_missing(ctx, finishing=True, declared_unassigned=declared)
        if miss:
            raise ToolError("NOT_COMPLETE", "; ".join(miss))
        res = _finish(ctx, {"status": "completed", "summary": summary, "topics": topics(ctx),
                            "unassigned": unassigned or [], "evidence": evidence_refs(ctx),
                            "coverage": ctx.store.scope_counts(ctx.task_id)})
        ctx.store.set_status(ctx.task_id, "completed", None)
        write_report(ctx.store, ctx.root, ctx.task_id, "final")
        return _ok("finish_topics", status="completed", topics=len(res["topics"]))

    keep = {"l1_open", "l2_read"}
    return ([t for t in nav_tools(nt) if t.name in keep] + search_tools(nt)
            + [topic_scope_next, record_topic, remove_topic, list_topics, finish_topics])


TOPICS_PROMPT = """You are the topic analyst of a document corpus (L0/L1/L2). A scheduled job froze the list of
documents for this run; generated topic reports are excluded. Produce the corpus topic map:

1. Call topic_scope_next repeatedly until done=true: it gives the L1 (title, summary, sections) of
   every document. Keep notes of candidate topics as you go.
2. Group documents into 4-10 topics; merge close topics; a document may belong to more than one.
   Do NOT force a document into a broad topic when its subject differs from the others there (for
   example hardware / energy vs. NLP models): give it its own topic, even with a single document.
3. For each topic, confirm it from SOURCE TEXT: open 1-2 representative fragments (l2_read, or
   search_grep / search_fulltext / search_vector to find them) and record_topic with 1-3 exact quotes.
   L1 summaries are not evidence.
4. Every document must end up in a topic, or in finish_topics(unassigned=[...]) with a reason.
5. finish_topics(summary). Work efficiently: record topics as soon as they are confirmed."""


def topics_kickoff(task, ctx):
    m = task["meta"] or {}
    return (f"[SCHEDULED RUN {m.get('run_id')}] {task['goal']}\nFrozen scope: {ctx.store.scope_counts(ctx.task_id)['total']} "
            f"documents (corpus snapshot at {m.get('frozen_at')}).\nBudget (enforced): {_budget(ctx)}")


def topics_resume(task, ctx, run_no):
    return (f"[harness] Process restarted (run {run_no}; Temporal activity retry or worker restart). Previous status "
            f"{task['status']} ({task['stop_reason'] or '-'}). Scope registry {ctx.store.scope_counts(ctx.task_id)}; "
            f"topics recorded: {[t['topic_id'] for t in topics(ctx)]}. Budget: {_budget(ctx)}. Continue; do not redo "
            "recorded topics.")


def topics_on_stop(ctx, stop):
    pend = [i["document_id"] for i in ctx.store.scope_items(ctx.task_id, "pending")]
    _, un = assignment(ctx)
    _finish(ctx, {"status": "partial" if stop.status == "paused" else stop.status, "stop_reason": stop.reason,
                  "topics": topics(ctx), "unread_documents": pend, "unassigned": [{"document_id": d, "reason":
                  "not assigned before the run stopped"} for d in un], "evidence": evidence_refs(ctx),
                  "coverage": ctx.store.scope_counts(ctx.task_id)})


register(Profile(
    name="topics", build_tools=topics_tools, use_mcp=False,
    build_prompt=lambda ctx, skills, mcp: TOPICS_PROMPT,
    kickoff=topics_kickoff, resume=topics_resume, missing=lambda ctx: topics_missing(ctx), on_stop=topics_on_stop,
))
