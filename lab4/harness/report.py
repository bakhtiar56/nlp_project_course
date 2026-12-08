"""Reports rendered deterministically from the durable store (no LLM needed).

reports/<task_id>/overview.md       incremental overview (sections written by the agent)
reports/<task_id>/final_report.md   overview + evidence + queries + sources + omissions + usage
reports/<task_id>/partial_report.md written when a run stops (paused/cancelled/failed)
"""
from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

from .store import TaskStore


def _write(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    tmp = path.with_name(f".{uuid.uuid4().hex}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)
    return True


def report_dir(root: Path, task_id: str) -> Path:
    return Path(root) / "reports" / task_id


def _body(section: dict) -> str:
    """Section markdown without a leading heading that repeats the section title."""
    lines = section["markdown"].strip().splitlines()
    first = lines[0].lstrip() if lines else ""
    def key(x: str) -> str:
        return "".join(ch for ch in x.lower() if ch.isalnum())
    if first.startswith("#") and key(first.lstrip("# ")) == key(section["title"]):
        lines = lines[1:]
    return "\n".join(lines).strip()


def render_overview(store: TaskStore, task_id: str) -> str:
    t = store.get_task(task_id)
    out = [f"# Overview: {task_id}", "", f"**Goal:** {t['goal']}", ""]
    for s in store.sections(task_id):
        out += [f"## {s['title']}", "", _body(s), ""]
    return "\n".join(out)


def write_overview(store: TaskStore, root: Path, task_id: str) -> str:
    p = report_dir(root, task_id) / "overview.md"
    _write(p, render_overview(store, task_id))
    return p.relative_to(root).as_posix()


def render_full(store: TaskStore, task_id: str, kind: str) -> str:
    t = store.get_task(task_id)
    lim = t["limits"]
    u = store.usage(task_id)
    lines = [f"# {'Final' if kind == 'final' else 'Partial'} report: {task_id}", "",
             f"- Status: **{t['status']}**" + (f" ({t['stop_reason']})" if t["stop_reason"] else ""),
             f"- Goal: {t['goal']}", "- Constraints:"]
    lines += [f"  - {c}" for c in t["constraints"]]
    lines += ["", "## Overview", ""]
    secs = store.sections(task_id)
    if secs:
        for s in secs:
            lines += [f"### {s['title']}", "", _body(s), ""]
    else:
        lines += ["_(no overview sections written yet)_", ""]
    ev = store.evidence(task_id)
    lines += [f"## Evidence ({len(ev)})", "", "| id | kind | claim | source | page | lines |", "|---|---|---|---|---|---|"]
    for e in ev:
        src = e["url"] or e["source_path"]
        lines.append(f"| {e['evidence_id']}{' (pinned)' if e['pinned'] else ''} | {e['kind']} | "
                     f"{e['claim'].replace('|', '/')[:200]} | {src} | {e['page'] or ''} | {e['start_line']}-{e['end_line']} |")
    cov = store.coverage(task_id)
    lines += ["", "## Local coverage", ""]
    lines += [f"- {c['path']}: {c['pages_read']} pages, {c['lines_read']} lines read" for c in cov] or ["- none"]
    qs = store.q("SELECT query, provider, page, results, new_urls FROM queries WHERE task_id=? ORDER BY id", task_id)
    if qs:
        lines += ["", f"## Search queries ({len(qs)})", ""]
        lines += [f"{i}. `{q['query']}` (p{q['page']}, {q['provider']}): {q['results']} results, {q['new_urls']} new"
                  for i, q in enumerate(qs, 1)]
    urls = store.q("SELECT * FROM urls WHERE task_id=? ORDER BY status, url_id", task_id)
    if urls:
        lines += ["", f"## Sources: discovered {len(urls)}, by status {json.dumps(store.queue_counts(task_id))}", "",
                  "| url_id | status | title | url / final url | reason or error |", "|---|---|---|---|---|"]
        for r in urls:
            fu = r["url"] + (f" → {r['final_url']}" if r["final_url"] and r["final_url"] != r["url"] else "")
            why = r["error"] or r["reason"] or ("not selected (unread)" if r["status"] == "discovered" else "")
            lines.append(f"| {r['url_id']} | {r['status']} | {(r['title'] or '')[:60].replace('|', '/')} | "
                         f"{fu[:120]} | {(why or '')[:120].replace('|', '/')} |")
        om = [r for r in urls if r["status"] != "done"]
        lines += ["", "### Omissions", "",
                  f"{len(om)} discovered URLs were not read: "
                  + ", ".join(f"{s}={n}" for s, n in store.queue_counts(task_id).items() if s != "done")
                  + ". Coverage refers to this frozen queue, not the whole web."]
    lines += ["", "## Resource use (cumulative across runs)", "", "| counter | used | limit |", "|---|---|---|"]
    pairs = [("tokens (total)", store.total_tokens(task_id), lim["max_total_tokens"]),
             ("model calls", u["llm_calls"], lim["max_model_calls"]), ("tool calls", u["tool_calls"], lim["max_tool_calls"]),
             ("search calls", u["search_calls"], lim["max_search_calls"]),
             ("HTTP requests", u["http_requests"], lim["max_http_requests"]),
             ("download bytes", u["download_bytes"], lim["max_download_bytes"])]
    lines += [f"| {a} | {b} | {c} |" for a, b, c in pairs]
    lines += ["", "Other counters: " + ", ".join(f"{k}={v}" for k, v in u.items()), ""]
    return "\n".join(lines)


def write_report(store: TaskStore, root: Path, task_id: str, kind: str) -> str:
    name = "final_report.md" if kind == "final" else "partial_report.md"
    p = report_dir(root, task_id) / name
    _write(p, render_full(store, task_id, kind))
    write_overview(store, root, task_id)
    return p.relative_to(root).as_posix()
