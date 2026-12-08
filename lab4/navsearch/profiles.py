"""Lab 3 agent profiles on the Lab 2 harness: ingest, main, deep, exhaustive.

  ingest      Lab 1 organizer agent (file tools, catalog, skills, MCP) + Lab 2 large-file tools
              + inspect_document / write_l1 / ingest_status; MCP index_levels writes L0/L1/L2 to ES.
  main        conversational; navigation + 6 search combinations + non-blocking delegation.
  deep        subagent: decomposes a natural-language assignment, several search rounds, evidence.
  exhaustive  subagent: fixed finite scope, durable visited registry, no top-k / vector / ranking.
"""
from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Optional, Union

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage
from langchain_core.tools import tool

from harness.context import HarnessContext
from harness.doc_tools import build_doc_tools
from harness.guards import budget_snapshot
from harness.profiles import Profile, register
from harness.report import write_report
from harness.task_tools import build_task_tools
from organizer.tools import _guard, _ok, build_catalog_tools, build_file_tools, build_skill_tool
from organizer.workspace import ToolError, file_hash, read_text_utf8

from . import subtasks
from .config import load_nav_config
from .embed import Embedder
from .es_index import LevelIndex
from .levels import Levels, detect_structure
from .tools import NavTools, cite_tool, exhaustive_tools, nav_tools, search_tools

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TRACES_DIR = PROJECT_ROOT / "traces"
BATCH = 6   # ingestion: max documents inspected but not yet built


def make_index(ctx: HarnessContext) -> LevelIndex:
    cfg = load_nav_config()
    return LevelIndex(cfg, Embedder(cfg, ctx.root / ".harness" / "embeddings.db"))


def _task_tools(ctx, names):
    return [t for t in build_task_tools(ctx) if t.name in names]


def _skill(ctx, skills):
    return build_skill_tool(skills, on_load=lambda n: ctx.store.add_loaded_skill(ctx.task_id, n))


def _budget(ctx) -> str:
    return json.dumps(budget_snapshot(ctx))


def _finish(ctx: HarnessContext, result: dict):
    tid = ctx.task_id
    u = ctx.store.usage(tid)
    result.update(task_id=tid, kind=ctx.task()["kind"], parent_task_id=ctx.task().get("parent_task_id"),
                  usage={"model_calls": u["llm_calls"], "tool_calls": u["tool_calls"],
                         "tokens": ctx.store.total_tokens(tid), "compactions": len(ctx.store.compactions(tid)),
                         "search_rounds": u.get("search_rounds", 0), "embed_calls": u.get("embed_calls", 0),
                         "runs": ctx.task()["runs"]})
    ctx.store.set_result(tid, result)
    out = ctx.root / "reports" / tid
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return result


def _as_list(v) -> list[str]:
    """Models sometimes send a bulleted string where a list is expected; accept both."""
    if v is None:
        return []
    if isinstance(v, str):
        return [x.strip().lstrip("-*0123456789. ").strip() for x in v.splitlines() if x.strip()]
    return [str(x) for x in v]


def evidence_refs(ctx, ids: list[str] | None = None) -> list[dict]:
    evs = ctx.store.evidence(ctx.task_id)
    if ids:
        evs = [e for e in evs if e["evidence_id"] in set(ids)]
    return [{"evidence_id": e["evidence_id"], "document_id": e["document_id"], "fragment_id": e.get("fragment_id"),
             "path": e["source_path"], "lines": f"{e['start_line']}-{e['end_line']}", "page": e["page"],
             "kind": e["kind"], "claim": e["claim"], "quote": e["quote"]} for e in evs]


# INGEST
def ingest_source(task) -> str:
    return (task["documents"] or ["input"])[0]


def ingest_state(ctx: HarnessContext, index: LevelIndex | None = None) -> dict:
    """Deterministic ingestion status for the task's source folder (what is left to do)."""
    ws, src = ctx.workspace, ingest_source(ctx.task())
    src_dir = ws.resolve(src)
    remaining = sorted(ws.rel(p) for p in src_dir.rglob("*") if p.is_file()) if src_dir.exists() else []
    levels = Levels(ws, ctx.catalog)
    prefix = src.strip("/").removeprefix("workspace/") + "/"
    batch = [d for d in ctx.catalog.documents() if (d.get("original_path") or "").startswith(prefix)]
    es_counts = {}
    if index is not None:
        try:
            r = index.es.search(index=index.cfg.l2, size=0, aggs={"d": {"terms": {"field": "document_id", "size": 5000}}})
            es_counts = {b["key"]: b["doc_count"] for b in r["aggregations"]["d"]["buckets"]}
        except Exception:  # noqa: BLE001 - index may not exist yet
            es_counts = {}
    docs = []
    for d in sorted(batch, key=lambda x: x["current_path"]):
        l1 = levels.load_l1(d["document_id"])
        empty = d.get("size_bytes", 1) == 0
        built = bool(l1 and l1["content_hash"] == d["content_hash"])
        indexed = built and es_counts.get(d["document_id"], 0) == l1["n_fragments"]
        docs.append({"document_id": d["document_id"], "path": d["current_path"], "empty": empty,
                     "l1_built": built, "indexed": indexed or empty,
                     "fragments": l1["n_fragments"] if l1 else 0})
    todo = [x for x in docs if not x["empty"] and not (x["l1_built"] and x["indexed"])]
    return {"source_folder": src, "files_left_in_source": remaining, "batch_documents": len(docs),
            "done": sum(1 for x in docs if x["l1_built"] and x["indexed"]), "empty": sum(1 for x in docs if x["empty"]),
            "todo": todo, "documents": docs}


def ingest_tools(ctx, settings, skills, mcp_tools):
    ws, cat = ctx.workspace, ctx.catalog
    levels = Levels(ws, cat)
    index = make_index(ctx)

    @tool("inspect_document")
    @_guard
    def inspect_document(path: str) -> str:
        """Structure hints for one document (input/ or data/): line count, pages, detected headings
        with line numbers and the first lines. Hints only - YOU decide the sections for write_l1."""
        p = ws.resolve(path)
        if not p.is_file():
            raise ToolError("NOT_FOUND", f"No such file: {path}")
        # Batch guardrail (bounded strategy change): at most BATCH documents inspected but not yet
        # built. Surveying the whole folder first wastes context - results vanish at compaction.
        h = file_hash(p)
        inspected = list((ctx.task()["meta"] or {}).get("inspected", []))
        if p.stat().st_size and h not in inspected:
            pending = []
            for x in inspected:
                e = next(iter(cat.by_hash(x)), None)
                l1 = levels.load_l1(e["document_id"]) if e else None
                if not (e and (e.get("size_bytes") == 0 or (l1 and l1["content_hash"] == x))):
                    pending.append(e["current_path"] if e else x[:19])
            if len(pending) >= BATCH:
                ctx.tracer.log("batch_gate", path=ws.rel(p), pending=pending)
                raise ToolError("FINISH_BATCH_FIRST", f"{len(pending)} inspected documents are not built yet: "
                                "move them, write_l1 and index_levels before inspecting more.",
                                pending=pending[:10])
            ctx.store.set_meta(ctx.task_id, inspected=inspected + [h])
        lines = read_text_utf8(p).splitlines()
        info = detect_structure(lines)
        heads = info["headings"]
        big = info["pages"] > 6 or len(lines) > 220
        entry = cat.find(ws.rel(p))
        return _ok("inspect_document", path=ws.rel(p), document_id=entry["document_id"] if entry else None,
                   bytes=p.stat().st_size, n_lines=info["n_lines"], non_blank_lines=info["non_blank_lines"],
                   pages=info["pages"], headings=heads[:70], headings_total=len(heads),
                   preview=[f"{i}: {ln}" for i, ln in enumerate(lines[:12], 1)],
                   advice=("large document: use doc_outline / read_pages (Lab 2 range reading) instead of cat"
                           if big else "small document: cat or head is fine"))

    @tool("write_l1")
    @_guard
    def write_l1(document_id: str, title: str, description: str, summary: str, keywords: list[str],
                 sections: list[dict]) -> str:
        """Create the document's L1 record and its L2 fragments. sections = ordered list of
        {title, start_line, end_line, summary?} that together cover every non-blank line (blank-line
        gaps allowed). Code validates ids/ranges/coverage and splits each section into L2 fragments.
        summary: 2-5 sentences of what the document is about (your words). Unchanged files are never
        rebuilt (outcome 'unchanged'). Next: index_levels(document_id) via MCP."""
        l1, frags, outcome = levels.build(document_id, title=title, description=description, summary=summary,
                                          keywords=keywords, sections=sections, task_id=ctx.task_id)
        ctx.tracer.log("l1_built", document_id=l1["document_id"], outcome=outcome, sections=len(l1["sections"]),
                       fragments=len(frags), detected_headings=l1["structure"]["detected_headings"],
                       section_titles=[s["title"] for s in l1["sections"]][:30])
        return _ok("write_l1", outcome=outcome, document_id=l1["document_id"], path=l1["path"],
                   sections=[{"section_id": s["section_id"], "title": s["title"],
                              "lines": f"{s['start_line']}-{s['end_line']}", "fragments": len(s["fragment_ids"])}
                             for s in l1["sections"]][:40],
                   n_fragments=len(frags), next_step=f"index_levels(document_id='{l1['document_id']}')")

    @tool("ingest_status")
    @_guard
    def ingest_status() -> str:
        """What is left: files still in the source folder, and batch documents whose L1 is not built
        or whose L2 fragments are not (all) in Elasticsearch. Verified against ES, not assumed."""
        st = ingest_state(ctx, index)
        return _ok("ingest_status", **{k: v for k, v in st.items() if k not in ("documents", "todo")},
                   todo=st["todo"][:30])

    @tool("finish_ingestion")
    @_guard
    def finish_ingestion(report: str) -> str:
        """Finish when ingest_status shows nothing left. report: short markdown of what was organized
        (folders), anything ambiguous, and content-dependent structure decisions you made."""
        st = ingest_state(ctx, index)
        if st["files_left_in_source"] or st["todo"]:
            raise ToolError("NOT_COMPLETE", "ingestion is not complete", files_left=st["files_left_in_source"][:20],
                            todo=[x["path"] for x in st["todo"]][:20])
        ctx.store.upsert_section(ctx.task_id, "report", "Ingestion report", report)
        Levels(ws, cat).write_l0()
        index.sync_l0(Levels(ws, cat))          # L0 in ES also lists empty documents (no L1)
        ctx.store.set_status(ctx.task_id, "completed", None)
        _finish(ctx, {"status": "completed", "report": report, "ingest": {k: v for k, v in st.items() if k != "todo"},
                      "es_counts": index.counts()})
        write_report(ctx.store, ws.root, ctx.task_id, "final")
        return _ok("finish_ingestion", status="completed", documents=st["batch_documents"], es=index.counts())

    file_tools = [t for t in build_file_tools(ws, cat) if t.name in ("ls", "cat", "head", "grep", "move")]
    cat_tools = [t for t in build_catalog_tools(ws, cat) if t.name in ("catalog_list", "catalog_get", "catalog_update")]
    doc = [t for t in build_doc_tools(ctx) if t.name in ("doc_outline", "read_pages", "read_lines")]
    mcp = [t for t in mcp_tools if t.name in ("index_levels", "levels_status", "index_status")]
    return (file_tools + cat_tools + [_skill(ctx, skills), inspect_document] + doc
            + [write_l1, ingest_status, finish_ingestion] + _task_tools(ctx, {"update_progress"}) + mcp)


INGEST_PROMPT = """You are the corpus ingestion agent (Lab 1 file organizer extended for Lab 3).
Workspace: input/ (unsorted), data/<topic>/ (organized), levels/ (L0/L1/L2, written by tools only).
MCP Elasticsearch: {mcp}

Job: organize every file of the source folder into data/<topic>/ and build the navigational corpus:
L0 (catalog of all documents) -> L1 (per document: title, description, summary, sections with line
ranges) -> L2 (all text in fragments, created by code from your sections), then index it in ES.

Rules
1. load_skill('ingest_corpus') first and follow it. Classify by CONTENT, not file names.
2. Read before you summarize: inspect_document, then cat/head (small) or doc_outline/read_pages (large).
3. YOU choose sections from the content (merge tiny headings, split long un-headed text into logical
   parts, keep chapter structure for manuals). Code checks your line ranges; fix and retry on INVALID_L1.
4. After write_l1 succeeds call index_levels(document_id) (MCP). ingest_status tells you what is left.
5. Process 3-5 documents per batch END TO END (read, move, write_l1, index_levels) before reading the
   next batch; never survey the whole folder first. Several independent tool calls per step are fine.
   Never redo finished documents.
6. When ingest_status shows nothing left, call finish_ingestion(report).
Skills: {skills}"""


def ingest_kickoff(task, ctx):
    st = ingest_state(ctx, make_index(ctx))
    return (f"[TASK {task['task_id']}] Ingest the folder '{ingest_source(task)}' into the corpus.\n"
            f"Goal: {task['goal']}\nFiles waiting: {len(st['files_left_in_source'])}; already done in this batch: "
            f"{st['done']}.\nBudget (enforced): {_budget(ctx)}\nStart with load_skill('ingest_corpus').")


def ingest_resume(task, ctx, run_no):
    st = ingest_state(ctx, make_index(ctx))
    return (f"[harness] Process restarted (run {run_no}); state restored from the checkpoint and task store. "
            f"Previous status: {task['status']} ({task['stop_reason'] or '-'}). Files still in the source folder: "
            f"{st['files_left_in_source'][:25]}. Batch documents done: {st['done']}/{st['batch_documents']}; not yet "
            f"built/indexed: {[x['path'] for x in st['todo']][:25]}. Budget: {_budget(ctx)}. Continue; do not redo "
            "finished documents (write_l1 on an unchanged file returns 'unchanged').")


def ingest_missing(ctx):
    st = ingest_state(ctx, make_index(ctx))
    out = []
    if st["files_left_in_source"]:
        out.append(f"{len(st['files_left_in_source'])} files still in {st['source_folder']}")
    if st["todo"]:
        out.append(f"{len(st['todo'])} documents without built+indexed L1/L2")
    return out or ["call finish_ingestion"]


class EmbedUsageRecorder(AgentMiddleware):
    """Charges embedding usage reported by the MCP index_levels tool to the task."""
    name = "EmbedUsageRecorder"

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx

    @staticmethod
    def usage_from(content) -> dict | None:
        """MCP results arrive as a string or as content blocks [{"type": "text", "text": "<json>"}]."""
        parts = [content] if isinstance(content, str) else [
            (b.get("text", "") if isinstance(b, dict) else str(b)) for b in (content or [])]
        for t in parts:
            try:
                d = json.loads(t)
            except (TypeError, ValueError):
                continue
            if isinstance(d, dict) and isinstance(d.get("embed_usage"), dict):
                return d["embed_usage"]
        return None

    async def awrap_tool_call(self, request, handler):
        res = await handler(request)
        if request.tool_call["name"] == "index_levels":
            u = self.usage_from(getattr(res, "content", None))
            if u:
                self.ctx.store.add_usage(self.ctx.task_id, embed_calls=int(u.get("embed_calls", 0)),
                                         embed_tokens=int(u.get("embed_tokens", 0)))
        return res


register(Profile(
    name="ingest", build_tools=ingest_tools,
    build_prompt=lambda ctx, skills, mcp: INGEST_PROMPT.format(mcp=mcp, skills=skills.metadata_block()),
    kickoff=ingest_kickoff, resume=ingest_resume, missing=ingest_missing,
    source_dirs=lambda task: tuple(d for d in task["documents"] if d.strip("/") != "input"),
    middleware=lambda ctx: [EmbedUsageRecorder(ctx)],
    required_skills={"write_l1": "ingest_corpus"},
))


# shared search prompt
SEARCH_RULES = """Corpus navigation (L0 -> L1 -> L2, always by id):
- l0_list: folders and the complete document list; l1_open(document_id): summary + sections with
  line/page ranges and fragment ids; l2_read(fragment_id | section_id | document_id+lines): source text.
- Three search methods on two levels: search_fulltext (BM25), search_grep (literal/regex, exact codes),
  search_vector (semantic, paraphrases), each with level='L1' (summaries/structure) or 'L2' (text).
  Combine them: grep for exact identifiers, vector for paraphrased questions, full-text for keywords.
- L1 summaries are NOT evidence. Conclusions cite L2: [document_id fragment_id Lx-y]. If the corpus
  does not support an answer, say "insufficient evidence in the corpus" and what you searched."""


# MAIN
MAIN_PROMPT = """You are the main assistant for a course/technical document corpus (hybrid navigational search).
{rules}

Answering
- Simple, specific questions: answer directly yourself after a few targeted searches and l2_read.
- Complex questions (compare/investigate across many documents, several sub-questions): delegate with
  delegate_deep_search(assignment) - write the assignment in natural language (what to find, compare,
  cite).
- Completeness requests ("read EVERY document in ...", "list ALL ...", "check the whole folder",
  "nothing may be missed") MUST go to delegate_exhaustive_search(assignment, folder): only that agent
  reads every fragment of a fixed scope and reports covered/uncovered scope; deep search samples by
  ranking and cannot guarantee completeness.
- Both return a task_id immediately and run in the background: tell the user the
  task_id and keep helping; use subtask_status / subtask_result when asked or when it is finished, and
  build your answer from the returned evidence (cite its document/fragment ids).
- Keep answers concise; end substantive answers with a Sources list of [document_id fragment_id Lx-y]."""


def main_tools(ctx, settings, skills, mcp_tools):
    index = make_index(ctx)
    nt = NavTools(ctx, index)
    root, store = ctx.root, ctx.store

    @tool("delegate_deep_search")
    @_guard
    def delegate_deep_search(assignment: str) -> str:
        """Start the deep-search subagent (non-blocking) for investigative questions - NOT for 'read every
        document / list all' requests (use delegate_exhaustive_search). Natural-language assignment, e.g.
        'Investigate checkpoint approaches in this corpus, compare their limitations and cite evidence.'
        Returns task_id immediately; it runs in the background with its own context and budget."""
        r = subtasks.launch(store, root=root, traces_dir=TRACES_DIR, parent_id=ctx.task_id, kind="deep",
                            assignment=assignment)
        ctx.tracer.log("delegate", kind="deep", assignment=assignment, result=r)
        return json.dumps({"tool": "delegate_deep_search", **r}, ensure_ascii=False)

    @tool("delegate_exhaustive_search")
    @_guard
    def delegate_exhaustive_search(assignment: str, folder: Optional[str] = None) -> str:
        """Use for every completeness request ('read every document in X', 'list ALL mentions of Y').
        Starts the exhaustive-search subagent (non-blocking): it fixes a finite scope from L0 (the
        folder hint, if given), reads EVERY document and fragment in it without top-k, and returns
        findings with sources plus covered/uncovered scope. Returns task_id immediately."""
        r = subtasks.launch(store, root=root, traces_dir=TRACES_DIR, parent_id=ctx.task_id, kind="exhaustive",
                            assignment=assignment, folder=folder)
        ctx.tracer.log("delegate", kind="exhaustive", assignment=assignment, folder=folder, result=r)
        return json.dumps({"tool": "delegate_exhaustive_search", **r}, ensure_ascii=False)

    @tool("subtask_status")
    @_guard
    def subtask_status(task_id: Optional[str] = None, wait_seconds: int = 0) -> str:
        """Status/progress of your subtasks (all, or one task_id). wait_seconds (max 60) waits for that
        subtask to finish first - only use it when the user asked you to wait."""
        kids = [t["task_id"] for t in store.children(ctx.task_id)]
        if task_id and task_id not in kids:
            raise ToolError("UNKNOWN_SUBTASK", f"{task_id} is not a subtask of this conversation; known: {kids}")
        deadline = time.monotonic() + max(0, min(int(wait_seconds or 0), 60))
        while task_id and time.monotonic() < deadline and store.get_task(task_id)["status"] in ("queued", "running"):
            time.sleep(2)
        sel = [task_id] if task_id else kids
        return _ok("subtask_status", subtasks=[subtasks.progress(store, t) for t in sel])

    @tool("subtask_result")
    @_guard
    def subtask_result(task_id: str) -> str:
        """The result of a finished (or stopped) subtask: status, conclusions, evidence references,
        open questions, usage, and for exhaustive tasks the covered/uncovered scope."""
        t = store.get_task(task_id)
        if not t or t.get("parent_task_id") != ctx.task_id:
            raise ToolError("UNKNOWN_SUBTASK", f"{task_id} is not a subtask of this conversation")
        if not t.get("result"):
            return _ok("subtask_result", task_id=task_id, status=t["status"], ready=False,
                       progress=subtasks.progress(store, task_id))
        store.set_notified(task_id, t["status"])
        return _ok("subtask_result", ready=True, **t["result"])

    @tool("cancel_subtask")
    @_guard
    def cancel_subtask(task_id: str) -> str:
        """Ask a running subtask to stop (it saves a partial result)."""
        t = store.get_task(task_id)
        if not t or t.get("parent_task_id") != ctx.task_id:
            raise ToolError("UNKNOWN_SUBTASK", f"{task_id} is not a subtask of this conversation")
        if t["status"] in ("queued", "running"):
            store.set_control(task_id, "cancel")
        return _ok("cancel_subtask", task_id=task_id, status=t["status"], requested=t["status"] in ("queued", "running"))

    return (nav_tools(nt) + search_tools(nt)
            + [delegate_deep_search, delegate_exhaustive_search, subtask_status, subtask_result, cancel_subtask])


def main_turn_start(ctx, msg: str) -> str:
    # each user turn is a new request: the no-progress read counter starts again
    ctx.turn_user_message = msg          # logged verbatim in conversation.md (history may be compacted)
    rsp = ctx.store.usage(ctx.task_id).get("reads_since_progress", 0)
    if rsp:
        ctx.store.add_usage(ctx.task_id, reads_since_progress=-rsp)
    notes = []
    for t in ctx.store.children(ctx.task_id):
        if t["status"] not in ("queued", "running") and t.get("notified_status") != t["status"]:
            notes.append(f"{t['task_id']} ({t['kind']}) is {t['status']}"
                         + (" - result ready (subtask_result)" if t.get("result") else ""))
            ctx.store.set_notified(t["task_id"], t["status"])
    running = [t["task_id"] for t in ctx.store.children(ctx.task_id) if t["status"] in ("queued", "running")]
    if running:
        notes.append("still running: " + ", ".join(running))
    return (f"[harness] subtask updates: {'; '.join(notes)}\n\n{msg}") if notes else msg


CITE_RX = re.compile(r"(doc-[0-9a-f]{10}(?:-\d+)?)#f(\d{3})(?:[^\]\n]{0,40}?L(\d+)\s*[-–]\s*(\d+))?")


def citation_check(ctx: HarnessContext, text: str) -> dict:
    """Deterministic check of the citations in an answer: fragment exists, lines inside it."""
    levels = Levels(ctx.workspace, ctx.catalog)
    out = []
    for m in CITE_RX.finditer(text or ""):
        fid = f"{m.group(1)}#f{m.group(2)}"
        f = levels.fragment(fid)
        ok = f is not None
        if ok and m.group(3):
            a, b = int(m.group(3)), int(m.group(4))
            ok = f["start_line"] <= a <= b <= f["end_line"] or (a <= f["end_line"] and b >= f["start_line"])
        item = {"fragment_id": fid, "lines": f"{m.group(3)}-{m.group(4)}" if m.group(3) else None, "valid": ok}
        if not ok and m.group(3):
            # report which fragment actually contains these lines
            a = int(m.group(3))
            real = next((g["fragment_id"] for g in levels.load_fragments(m.group(1))
                         if g["start_line"] <= a <= g["end_line"]), None)
            item["lines_are_in"] = real
        out.append(item)
    return {"citations": len(out), "valid": sum(1 for x in out if x["valid"]), "items": out[:30]}


def main_turn_end(ctx, messages):
    last = next((m for m in reversed(messages) if isinstance(m, AIMessage) and not m.tool_calls), None)
    text = str(last.content) if last else ""
    chk = citation_check(ctx, text)
    ctx.tracer.log("turn_answer", answer=text[:4000], citation_check=chk)
    ctx.store.event(ctx.task_id, "turn_answer", {"chars": len(text), "citation_check": chk})
    out = ctx.root / "reports" / ctx.task_id
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "conversation.md", "a", encoding="utf-8") as fh:
        user = getattr(ctx, "turn_user_message", None)
        if user is None:
            human = next((m for m in reversed(messages) if m.type == "human"), None)
            user = str(human.content) if human else ""
        fh.write(f"\n## Turn (run {ctx.run_no})\n\n**User:** {user}\n\n"
                 f"**Assistant:**\n\n{text}\n\n_citation check: {chk['valid']}/{chk['citations']} valid_\n"
                 + "".join(f"- _invalid citation {x['fragment_id']} L{x['lines']}: those lines are in "
                           f"{x.get('lines_are_in') or 'no fragment'}_\n" for x in chk["items"] if not x["valid"]))


register(Profile(
    name="main", build_tools=main_tools, use_mcp=False, conversational=True,
    build_prompt=lambda ctx, skills, mcp: MAIN_PROMPT.format(rules=SEARCH_RULES),
    kickoff=lambda task, ctx: task["goal"], on_turn_start=main_turn_start, on_turn_end=main_turn_end,
    resume=lambda task, ctx, run_no: "[harness] Conversation resumed in a new process; history restored.",
    missing=lambda ctx: [],
))


# DEEP
DEEP_PROMPT = """You are the deep-search subagent. You received a natural-language assignment from the main
agent. You have your own context; the main agent sees only your final result.
{rules}

Method
1. Decompose the assignment into 2-5 sub-questions (update_progress plan).
2. For each: several search rounds mixing methods and levels (L1 to find documents, L2 to find text),
   navigate L0 -> L1 -> L2 and read the relevant fragments.
3. Save every supporting quote with cite_evidence (exact sentence from a fragment you read). Follow
   cross-document links (e.g. system X uses library Y -> search what is known about Y).
4. Finish with finish_investigation: answer, conclusions (each with evidence_ids, or marked
   unsupported), open questions. Do not stop without calling it."""


def deep_tools(ctx, settings, skills, mcp_tools):
    nt = NavTools(ctx, make_index(ctx))

    @tool("finish_investigation")
    @_guard
    def finish_investigation(answer: str, conclusions: list[dict], open_questions: Union[list[str], str] = None) -> str:
        """Finish and return the result to the main agent. conclusions = [{"statement": str,
        "evidence_ids": ["E001", ...]}]; a conclusion without evidence must say so in the statement
        ("unsupported: ..."). open_questions: what the corpus does not answer."""
        open_questions = _as_list(open_questions)
        miss = deep_missing(ctx, finishing=True)
        if miss:
            raise ToolError("NOT_COMPLETE", "investigation not complete: " + "; ".join(miss))
        for c in conclusions:
            if isinstance(c, dict) and isinstance(c.get("evidence_ids"), str):
                c["evidence_ids"] = [x.strip() for x in c["evidence_ids"].replace(";", ",").split(",") if x.strip()]
        known = {e["evidence_id"] for e in ctx.store.evidence(ctx.task_id)}
        bad = [c for c in conclusions if not isinstance(c, dict) or not c.get("statement")]
        unknown = sorted({i for c in conclusions if isinstance(c, dict) for i in (c.get("evidence_ids") or [])} - known)
        if bad or unknown:
            raise ToolError("INVALID_CONCLUSIONS", "each conclusion needs a statement; unknown evidence ids: "
                            + ", ".join(unknown))
        unsupported = [c["statement"] for c in conclusions if not c.get("evidence_ids")]
        res = _finish(ctx, {"status": "completed", "assignment": ctx.task()["goal"], "answer": answer,
                            "conclusions": conclusions, "unsupported_conclusions": unsupported,
                            "open_questions": open_questions, "evidence": evidence_refs(ctx)})
        ctx.store.upsert_section(ctx.task_id, "answer", "Answer", answer)
        ctx.store.set_status(ctx.task_id, "completed", None)
        write_report(ctx.store, ctx.root, ctx.task_id, "final")
        return _ok("finish_investigation", status="completed", evidence=len(res["evidence"]))

    return (nav_tools(nt) + search_tools(nt) + [cite_tool(nt), finish_investigation]
            + _task_tools(ctx, {"update_progress"}))


def deep_missing(ctx, finishing=False):
    u = ctx.store.usage(ctx.task_id)
    out = []
    if u.get("search_rounds", 0) < 2:
        out.append(f"search rounds {u.get('search_rounds', 0)}/2")
    if not ctx.store.evidence(ctx.task_id):
        out.append("no cited evidence (cite_evidence)")
    if not finishing and not out:
        out.append("call finish_investigation")
    return out


def sub_kickoff(task, ctx):
    hint = (task["meta"] or {}).get("scope_hint")
    return (f"[SUBTASK {task['task_id']}] from main agent {task.get('parent_task_id')}\nAssignment (natural "
            f"language): {task['goal']}\n" + (f"Scope hint: folder '{hint}'\n" if hint else "")
            + "Constraints:\n" + "\n".join(f"  - {c}" for c in task["constraints"])
            + f"\nBudget (enforced; your spending also counts toward the parent): {_budget(ctx)}")


def sub_resume(task, ctx, run_no):
    extra = ""
    if task["kind"] == "exhaustive":
        extra = (f" Scope registry: {ctx.store.scope_counts(ctx.task_id)} (scope {(task['meta'] or {}).get('scope')}); "
                 "scope_next continues from the first unvisited fragment.")
    return (f"[harness] Process restarted (run {run_no}); context restored from the checkpoint. Previous status "
            f"{task['status']} ({task['stop_reason'] or '-'}). Evidence/findings saved: "
            f"{len(ctx.store.evidence(ctx.task_id))}.{extra} Budget: {_budget(ctx)}. Continue the assignment; do not "
            "redo recorded work.")


def sub_on_stop(ctx, stop):
    """Partial result for the parent (status, evidence so far, processed/remaining scope)."""
    t = ctx.task()
    res = {"status": "partial" if stop.status == "paused" else stop.status, "stop_reason": stop.reason,
           "assignment": t["goal"], "evidence": evidence_refs(ctx),
           "resume_with": f"python -m navsearch.cli resume {ctx.task_id}  (after raising limits if needed)"}
    if t["kind"] == "exhaustive":
        res.update(coverage_report(ctx))
    _finish(ctx, res)


class SearchFirst(AgentMiddleware):
    """After FREE_READS navigation reads (l1_open/l2_read), refuse further reads until the deep
    agent has made at least 2 search rounds."""
    name = "SearchFirst"
    FREE_READS = 6

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx

    async def awrap_tool_call(self, request, handler):
        call = request.tool_call
        if call["name"] in ("l1_open", "l2_read"):
            u = self.ctx.store.usage(self.ctx.task_id)
            if u.get("search_rounds", 0) < 2 and u.get("deep_reads", 0) >= self.FREE_READS:
                from langchain_core.messages import ToolMessage
                self.ctx.tracer.log("search_first_gate", tool=call["name"], reads=u.get("deep_reads", 0))
                return ToolMessage(content=json.dumps({"ok": False, "tool": call["name"], "error": {
                    "code": "SEARCH_FIRST", "message": f"Not executed: {u.get('deep_reads', 0)} reads but "
                    f"{u.get('search_rounds', 0)} search rounds. Decompose the assignment and run search rounds "
                    "(search_fulltext / search_grep / search_vector on L1 and L2) to find the relevant fragments, "
                    "then read those."}}), tool_call_id=call["id"], name=call["name"], status="error")
            self.ctx.store.add_usage(self.ctx.task_id, deep_reads=1)
        return await handler(request)


register(Profile(
    name="deep", build_tools=deep_tools, use_mcp=False,
    build_prompt=lambda ctx, skills, mcp: DEEP_PROMPT.format(rules=SEARCH_RULES),
    kickoff=sub_kickoff, resume=sub_resume, missing=lambda ctx: deep_missing(ctx), on_stop=sub_on_stop,
    middleware=lambda ctx: [SearchFirst(ctx)],
))


# EXHAUSTIVE
EXHAUSTIVE_PROMPT = """You are the exhaustive-search subagent. You must examine EVERY document and EVERY L2
fragment of a finite scope - no ranking, no top-k, no vector search, no skipping by summary.

Method
1. l0_list to see folders; fix the scope with scope_open(folder=..., document_ids=...) - use the scope
   hint from the assignment when given. The scope is then frozen in a durable registry.
2. Loop: scope_next returns the full text of the next unvisited fragments; record every relevant
   mention with record_finding (exact quote, one per mention, also mentions phrased in other words);
   repeat until done=true. L1 (l1_open) may guide you but never justifies skipping L2 text.
3. Optionally cross-check with grep_all / fulltext_all - read every page (cursor until null).
4. finish_traversal(summary) - refused until every fragment is visited and every started
   grep_all/fulltext_all traversal is complete."""


def coverage_report(ctx) -> dict:
    st = ctx.store
    items = st.scope_items(ctx.task_id)
    docs: dict[str, dict] = {}
    for it in items:
        d = docs.setdefault(it["document_id"], {"document_id": it["document_id"], "path": it["path"],
                                                "fragments": 0, "visited": 0, "remaining_ranges": []})
        d["fragments"] += 1
        if it["status"] == "visited":
            d["visited"] += 1
        else:
            d["remaining_ranges"].append(f"L{it['start_line']}-{it['end_line']}")
    return {"scope": (ctx.task()["meta"] or {}).get("scope"), "coverage": st.scope_counts(ctx.task_id),
            "covered_documents": [d["path"] for d in docs.values() if d["visited"] == d["fragments"]],
            "uncovered": [d for d in docs.values() if d["visited"] < d["fragments"]],
            "traversals": [{"tool": t["tool"], "args": t["args"], "total": t["total"], "pages_read": t["pages_read"],
                            "complete": bool(t["done"])} for t in st.traversals(ctx.task_id)]}


def exhaustive_missing(ctx, finishing=False):
    st, tid = ctx.store, ctx.task_id
    c = st.scope_counts(tid)
    out = []
    if not c["total"]:
        out.append("scope not fixed (scope_open)")
    elif c["pending"]:
        out.append(f"{c['pending']} of {c['total']} fragments not visited")
    open_tr = [t for t in st.traversals(tid) if not t["done"]]
    if open_tr:
        out.append(f"{len(open_tr)} grep_all/fulltext_all traversals have unread pages")
    if not finishing and not out:
        out.append("call finish_traversal")
    return out


def exhaustive_tools_all(ctx, settings, skills, mcp_tools):
    nt = NavTools(ctx, make_index(ctx), exhaustive=True)

    @tool("finish_traversal")
    @_guard
    def finish_traversal(summary: str) -> str:
        """Finish: refused unless every fragment in scope was visited and all traversals are complete.
        summary: the complete answer to the assignment, listing every finding with its source."""
        miss = exhaustive_missing(ctx, finishing=True)
        if miss:
            raise ToolError("NOT_COMPLETE", "traversal not complete: " + "; ".join(miss),
                            progress=ctx.store.scope_counts(ctx.task_id))
        res = _finish(ctx, {"status": "completed", "assignment": ctx.task()["goal"], "answer": summary,
                            "findings": evidence_refs(ctx), **coverage_report(ctx)})
        ctx.store.upsert_section(ctx.task_id, "answer", "Findings", summary)
        ctx.store.set_status(ctx.task_id, "completed", None)
        write_report(ctx.store, ctx.root, ctx.task_id, "final")
        return _ok("finish_traversal", status="completed", findings=len(res["findings"]), coverage=res["coverage"])

    return nav_tools(nt) + exhaustive_tools(nt) + [finish_traversal]


register(Profile(
    name="exhaustive", build_tools=exhaustive_tools_all, use_mcp=False,
    build_prompt=lambda ctx, skills, mcp: EXHAUSTIVE_PROMPT,
    kickoff=sub_kickoff, resume=sub_resume, missing=lambda ctx: exhaustive_missing(ctx), on_stop=sub_on_stop,
))
