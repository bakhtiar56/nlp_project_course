"""Topic report: deterministic rendering from the harness task + idempotent publication at L0.

Publication steps (each idempotent, so an Activity retry never creates a second report):
  1. write data/_reports/topics_<run>.md   (fixed path per run id; rewritten only if content differs)
  2. register in the Lab 1 catalog          (register_external is idempotent by path)
  3. L1/L2 for the report + ES index        (unchanged file -> 'unchanged'; ES ids = document/fragment ids)
  4. levels/reports.json history + latest   (keyed by run id) and L0 (levels/l0.json, ES lab*-l0)
The content uses only stored timestamps (no wall clock), so re-rendering after a retry is identical.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from harness.runner import open_store
from navsearch.config import load_nav_config
from navsearch.embed import Embedder
from navsearch.es_index import LevelIndex
from navsearch.levels import Levels, detect_structure
from organizer.catalog import Catalog
from organizer.tools import _TOOL_LOCK
from organizer.workspace import Workspace

REPORTS_DIR = "data/_reports"


def run_slug(run_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9-]+", "", run_id.replace("T", "-").replace(":", ""))[:80]


def report_path(run_id: str) -> str:
    return f"{REPORTS_DIR}/topics_{run_slug(run_id)}.md"


def render(root: Path, task_id: str, run_meta: dict) -> tuple[str, dict]:
    st = open_store(root)
    try:
        t = st.get_task(task_id)
        res = t.get("result") or {}
        items = st.scope_items(task_id)
        cov = st.scope_counts(task_id)
        u = st.usage(task_id)
        tokens = st.total_tokens(task_id)
    finally:
        st.close()
    ws = Workspace(root)
    lv = Levels(ws, Catalog(ws))
    path_of = {i["document_id"]: i["path"] for i in items}
    title_of = {}
    for i in items:
        l1 = lv.load_l1(i["document_id"]) or {}
        title_of[i["document_id"]] = l1.get("title") or i["path"]
    status = res.get("status") or t["status"]
    complete = status == "completed" and cov["pending"] == 0
    ev = {e["evidence_id"]: e for e in res.get("evidence", [])}
    L = [f"# Corpus topic report - {run_meta['run_id']}", ""]
    L.append(f"- **Status:** {'COMPLETE' if complete else 'PARTIAL - ' + str(res.get('stop_reason') or status)}")
    L.append(f"- **Run id:** `{run_meta['run_id']}` (Temporal workflow `{run_meta.get('workflow_id')}`, "
             f"scheduled for {run_meta.get('scheduled_at')})")
    L.append(f"- **Corpus snapshot:** {cov['total']} documents frozen from L0 at {run_meta.get('frozen_at')} "
             f"(folder `_reports` excluded); L1 read for {cov['visited']}/{cov['total']}")
    L.append(f"- **Analysis task:** harness task `{task_id}` ({t['runs']} process run(s), {u['llm_calls']} model "
             f"calls, {tokens:,} tokens, finished {t.get('completed_at') or t['updated_at']})")
    L += ["", "## Summary", "", (res.get("summary") or "(no summary: the analysis did not finish)").strip(), ""]
    L += ["## Topics", ""]
    tps = res.get("topics") or []
    if not tps:
        L.append("_No topics were recorded._")
    for k, tp in enumerate(tps, 1):
        L += [f"### {k}. {tp['name']}", "", f"`{tp['topic_id']}` - {tp['description']}", "",
              f"Documents ({len(tp['document_ids'])}):"]
        # links relative to data/_reports/ so they open from the report file itself
        L += [f"- `{d}` [{title_of.get(d, d)}](../{path_of.get(d, '').removeprefix('data/')}) - `{path_of.get(d, '')}`"
              for d in tp["document_ids"]]
        quotes = [ev[i] for i in tp.get("evidence_ids", []) if i in ev]
        L += ["", "Evidence (L2):" if quotes else "Evidence: _none recorded - topic based on L1 summaries only (unverified)_"]
        for e in quotes:
            L.append(f"> {e['quote']}  \n> - `{e['document_id']}` `{e['fragment_id']}` lines {e['lines']} ({e['path']})")
        L.append("")
    un = res.get("unassigned") or []
    unread = res.get("unread_documents") or []
    L += ["## Not covered", ""]
    if not un and not unread:
        L.append("Every document in the snapshot was read (L1) and assigned to a topic.")
    for d in unread:
        L.append(f"- `{d}` {path_of.get(d, '')} - **L1 not read** (run stopped: {res.get('stop_reason')})")
    for x in un:
        if x.get("document_id") not in unread:
            L.append(f"- `{x.get('document_id')}` {path_of.get(x.get('document_id'), '')} - {x.get('reason')}")
    L += ["", "## Coverage", "", "| document_id | path | L1 read | topics |", "|---|---|---|---|"]
    for i in items:
        in_t = [tp["topic_id"] for tp in tps if i["document_id"] in tp["document_ids"]]
        L.append(f"| `{i['document_id']}` | {i['path']} | {'yes' if i['status'] == 'visited' else 'NO'} | "
                 f"{', '.join(in_t) or '-'} |")
    text = "\n".join(L).rstrip() + "\n"
    info = {"status": "complete" if complete else "partial", "topics": len(tps), "scope_documents": cov["total"],
            "read": cov["visited"], "content_hash": "sha256:" + hashlib.sha256(text.encode()).hexdigest()}
    return text, info


def _sections(lines: list[str]) -> list[dict]:
    heads = [h for h in detect_structure(lines)["headings"] if h["level"] <= 3]
    starts = [1] + [h["line"] for h in heads if h["line"] > 1]
    titles = [heads[0]["title"] if heads and heads[0]["line"] == 1 else "Report"] + [h["title"] for h in heads if h["line"] > 1]
    out = []
    for i, s in enumerate(starts):
        e = (starts[i + 1] - 1) if i + 1 < len(starts) else len(lines)
        if any(x.strip() for x in lines[s - 1:e]):
            out.append({"title": titles[i][:150], "start_line": s, "end_line": e})
    return out


def publish(root: Path, task_id: str, run_meta: dict, fail_after_write: bool = False) -> dict:
    text, info = render(root, task_id, run_meta)
    ws = Workspace(root)
    rel = report_path(run_meta["run_id"])
    p = ws.resolve(rel)
    with _TOOL_LOCK:
        p.parent.mkdir(parents=True, exist_ok=True)
        wrote = not p.exists() or p.read_text(encoding="utf-8") != text
        if wrote:
            tmp = p.with_suffix(".md.tmp")
            tmp.write_text(text, encoding="utf-8", newline="\n")
            tmp.replace(p)
        if fail_after_write:
            raise RuntimeError("injected failure after writing the report file (before registration)")
        cat = Catalog(ws)
        title = f"Corpus topic report {run_meta['run_id']}"
        entry, created = cat.register_external(p, "_reports", f"temporal:{run_meta.get('workflow_id')}", title,
                                               notes="generated topic report (excluded from topic analysis input)")
        lv = Levels(ws, cat)
        lines = text.splitlines()
        l1, frags, outcome = lv.build(
            entry["document_id"], title=title,
            description=f"Generated corpus topic report ({info['status']}) for scheduled run {run_meta['run_id']}.",
            summary=(f"Topic map of {info['scope_documents']} corpus documents with {info['topics']} topics, "
                     f"their documents and L2 evidence quotes; status {info['status']}."),
            keywords=["topic report", run_meta["run_id"], info["status"]], sections=_sections(lines), task_id=task_id)
        idx = lv.reports_index()
        hist = [h for h in idx["history"] if h["run_id"] != run_meta["run_id"]]
        hist.append({"run_id": run_meta["run_id"], "workflow_id": run_meta.get("workflow_id"),
                     "scheduled_at": run_meta.get("scheduled_at"), "path": rel, "document_id": entry["document_id"],
                     "status": info["status"], "topics": info["topics"], "scope_documents": info["scope_documents"],
                     "task_id": task_id})
        hist.sort(key=lambda h: h.get("scheduled_at") or "")
        latest = hist[-1]
        lv.write_reports_index({"latest": {k: latest[k] for k in ("run_id", "path", "document_id", "status")},
                                "history": hist})
        lv.write_l0()
    cfg = load_nav_config()
    li = LevelIndex(cfg, Embedder(cfg, root / ".harness" / "embeddings.db"))
    ixr = li.index_document(lv, entry["document_id"])
    li.sync_l0(lv)
    return {"path": rel, "document_id": entry["document_id"], "file_written": wrote, "catalog_created": created,
            "l1_outcome": outcome, "fragments": len(frags), "es_ok": ixr.get("ok"), **info}
