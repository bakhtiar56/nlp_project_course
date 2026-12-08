"""Harness CLI.

  python -m harness.cli new --kind local --goal "..." [--constraint ...] [--doc ...] [--limits f.json]
                            [--set key=value ...] [--task-id ID] [--search-provider fixture|duckduckgo|wikipedia|auto] [--run]
  python -m harness.cli run|resume TASK_ID [--message TEXT] [--no-mcp]
  python -m harness.cli status TASK_ID [--json]      python -m harness.cli list
  python -m harness.cli pause TASK_ID                python -m harness.cli cancel TASK_ID
  python -m harness.cli limits TASK_ID --set max_total_tokens=900000 ...
  python -m harness.cli report TASK_ID
  python -m harness.cli chat TASK_ID                 (interactive: text = user turn; /status /resume /cancel
                                                      /limits k=v /report /exit; Ctrl+C during a run = pause)
pause/cancel work across processes: the running process sees the request within ~1 s, cancels
the in-flight model/HTTP call, saves state and a partial report.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

from organizer.config import PROJECT_ROOT, load_settings

from .limits import load_limits
from .report import write_report
from .runner import open_store, run_task
from .store import TaskStore


def _root(args) -> Path:
    return Path(args.root or os.environ.get("WORKSPACE_DIR") or PROJECT_ROOT / "workspace").resolve()


def _traces() -> Path:
    return Path(os.environ.get("TRACES_DIR", PROJECT_ROOT / "traces")).resolve()


def print_status(store: TaskStore, task_id: str, as_json=False):
    t = store.get_task(task_id)
    if not t:
        sys.exit(f"unknown task {task_id}")
    u = store.usage(task_id)
    lim = t["limits"]
    info = {
        "task_id": task_id, "kind": t["kind"], "status": t["status"], "stop_reason": t["stop_reason"],
        "control": t["control"], "runs": t["runs"], "goal": t["goal"], "plan": t["plan"],
        "progress": t["progress"], "evidence": len(store.evidence(task_id)),
        "sections": [s["section_id"] for s in store.sections(task_id)], "queue": store.queue_counts(task_id),
        "coverage": store.coverage(task_id), "compactions": len(store.compactions(task_id)),
        "usage": u, "total_tokens": store.total_tokens(task_id),
        "budget": {k: f"{v}/{lim[k2]}" for k, v, k2 in [
            ("tokens", store.total_tokens(task_id), "max_total_tokens"), ("model_calls", u["llm_calls"], "max_model_calls"),
            ("tool_calls", u["tool_calls"], "max_tool_calls"), ("search_calls", u["search_calls"], "max_search_calls"),
            ("http_requests", u["http_requests"], "max_http_requests"),
            ("download_bytes", u["download_bytes"], "max_download_bytes"),
            ("wall_seconds", round(u["wall_seconds"]), "max_wall_seconds")]},
    }
    if as_json:
        print(json.dumps(info, indent=2, ensure_ascii=False))
        return
    print(f"{task_id} [{t['kind']}] status={t['status']}" + (f" ({t['stop_reason']})" if t["stop_reason"] else "")
          + f" runs={t['runs']}")
    print(f"  goal: {t['goal'][:160]}")
    print(f"  evidence={info['evidence']} sections={info['sections']} compactions={info['compactions']} queue={info['queue']}")
    for c in info["coverage"]:
        print(f"  coverage {c['path']}: {c['pages_read']} pages / {c['lines_read']} lines")
    print("  budget: " + ", ".join(f"{k}={v}" for k, v in info["budget"].items()))
    if t["plan"]:
        print("  plan: " + "; ".join(f"[{p['status']}] {p['step']}" for p in t["plan"])[:600])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="harness")
    ap.add_argument("--root", help="task root (default: WORKSPACE_DIR or ./workspace)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new")
    n.add_argument("--kind", choices=["local", "web"], required=True)
    n.add_argument("--goal", required=True)
    n.add_argument("--constraint", action="append", default=[])
    n.add_argument("--doc", action="append", default=[])
    n.add_argument("--limits")
    n.add_argument("--set", action="append", default=[])
    n.add_argument("--task-id")
    n.add_argument("--search-provider", default="auto", choices=["fixture", "langsearch", "duckduckgo", "wikipedia", "auto"])
    n.add_argument("--run", action="store_true")
    n.add_argument("--no-mcp", action="store_true")
    for name in ("run", "resume"):
        r = sub.add_parser(name)
        r.add_argument("task_id")
        r.add_argument("--message")
        r.add_argument("--no-mcp", action="store_true")
        r.add_argument("--no-auto-continue", action="store_true")
    s = sub.add_parser("status")
    s.add_argument("task_id")
    s.add_argument("--json", action="store_true")
    sub.add_parser("list")
    for name in ("pause", "cancel", "report"):
        sub.add_parser(name).add_argument("task_id")
    lm = sub.add_parser("limits")
    lm.add_argument("task_id")
    lm.add_argument("--set", action="append", default=[])
    c = sub.add_parser("chat")
    c.add_argument("task_id")
    c.add_argument("--no-mcp", action="store_true")
    args = ap.parse_args(argv)

    root = _root(args)
    store = open_store(root)
    settings = None

    def _run(task_id, message=None, no_mcp=False, auto=True):
        nonlocal settings
        settings = settings or load_settings()
        store.close()
        return asyncio.run(run_task(root=root, task_id=task_id, settings=settings, traces_dir=_traces(),
                                    user_message=message, use_mcp=not no_mcp, auto_continue=auto))

    if args.cmd == "new":
        model = os.environ.get("LLM_MODEL")
        limits = load_limits(args.limits, args.set, model=model)
        t = store.create_task(task_id=args.task_id, kind=args.kind, goal=args.goal, constraints=args.constraint,
                              documents=args.doc, root=str(root), limits=limits, search_provider=args.search_provider)
        print(f"created {t['task_id']} (status queued, thread {t['thread_id']})")
        if args.run:
            _run(t["task_id"], no_mcp=args.no_mcp)
    elif args.cmd in ("run", "resume"):
        t = store.get_task(args.task_id)
        if not t:
            sys.exit(f"unknown task {args.task_id}")
        if args.cmd == "resume" and t["status"] not in ("paused", "failed", "running", "queued"):
            sys.exit(f"task is {t['status']}; nothing to resume")
        _run(args.task_id, args.message, args.no_mcp, not args.no_auto_continue)
    elif args.cmd == "status":
        print_status(store, args.task_id, args.json)
    elif args.cmd == "list":
        for t in store.list_tasks():
            print(f"{t['task_id']:<24} {t['kind']:<6} {t['status']:<10} {(t['stop_reason'] or '')[:60]}")
    elif args.cmd in ("pause", "cancel"):
        t = store.get_task(args.task_id)
        if not t:
            sys.exit(f"unknown task {args.task_id}")
        if t["status"] == "running":
            store.set_control(args.task_id, args.cmd)
            print(f"{args.cmd} requested; the running process stops at the next check (<= ~1 s)")
        elif args.cmd == "cancel" and t["status"] in ("queued", "paused", "failed"):
            store.set_status(args.task_id, "cancelled", "cancelled by user while not running")
            print("cancelled; partial report:", write_report(store, root, args.task_id, "partial"))
        elif args.cmd == "pause" and t["status"] == "queued":
            store.set_status(args.task_id, "paused", "paused by user before start")
        else:
            print(f"task is {t['status']}; nothing to {args.cmd}")
    elif args.cmd == "limits":
        lim = store.limits(args.task_id).with_overrides(args.set)
        store.set_limits(args.task_id, lim)
        print("limits updated (accumulated usage is kept):")
        print_status(store, args.task_id)
    elif args.cmd == "report":
        print(write_report(store, root, args.task_id,
                           "final" if store.get_task(args.task_id)["status"] == "completed" else "partial"))
    elif args.cmd == "chat":
        print_status(store, args.task_id)
        while True:
            try:
                line = input("you> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not line:
                continue
            if line in ("/exit", "/quit"):
                break
            store = open_store(root)
            if line == "/status":
                print_status(store, args.task_id)
            elif line == "/resume":
                _run(args.task_id, no_mcp=args.no_mcp)
            elif line == "/cancel":
                store.set_status(args.task_id, "cancelled", "cancelled by user in chat")
                print("cancelled; partial report:", write_report(store, root, args.task_id, "partial"))
            elif line.startswith("/limits"):
                lim = store.limits(args.task_id).with_overrides(line.split()[1:])
                store.set_limits(args.task_id, lim)
                print_status(store, args.task_id)
            elif line == "/report":
                print(write_report(store, root, args.task_id, "partial"))
            else:
                try:
                    _run(args.task_id, message=line, no_mcp=args.no_mcp)
                except KeyboardInterrupt:
                    print("(interrupted: task paused)")
    store.close()


if __name__ == "__main__":
    main()
