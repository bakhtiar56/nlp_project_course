"""Lab 3 command line.

  python -m navsearch.cli prepare [--fresh]                 copy fixtures/corpus/input -> workspace/input
  python -m navsearch.cli ingest --folder input [--task-id ID]          (agentic ingestion; resumes if ID exists)
  python -m navsearch.cli ingest --folder new_files --task-id ingest-new  (separate new-files batch)
  python -m navsearch.cli chat  [--session main]            conversational main agent (/tasks /result ID /exit)
  python -m navsearch.cli ask "question" [--session main]   one conversational turn (scriptable)
  python -m navsearch.cli status|resume|pause|cancel TASK_ID   (cancel also stops running subtasks)
  python -m navsearch.cli tasks                             all tasks with parent/child relations
  python -m navsearch.cli levels                            L0 summary + Elasticsearch counts
  python -m navsearch.cli limits TASK_ID --set key=value
  python -m navsearch.cli manifest                          freeze fixtures/MANIFEST.json from the catalog
  python -m navsearch.cli worker TASK_ID                    (internal: detached subagent process)
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _root(args) -> Path:
    r = Path(args.root or os.environ.get("WORKSPACE_DIR") or PROJECT_ROOT / "workspace").resolve()
    os.environ["WORKSPACE_DIR"] = str(r)      # the MCP server process works on the same root
    return r


def _traces() -> Path:
    return Path(os.environ.get("TRACES_DIR", PROJECT_ROOT / "traces")).resolve()


def main(argv=None):
    ap = argparse.ArgumentParser(prog="navsearch")
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--fresh", action="store_true", help="move an existing workspace aside first")
    g = sub.add_parser("ingest")
    g.add_argument("--folder", required=True, help="folder inside the workspace holding the files to ingest")
    g.add_argument("--task-id")
    g.add_argument("--goal", help="the user's organization request (default: organize by topic)")
    g.add_argument("--set", action="append", default=[])
    g.add_argument("--no-run", action="store_true")
    for name in ("chat", "ask"):
        c = sub.add_parser(name)
        c.add_argument("--session", default="main")
        if name == "ask":
            c.add_argument("message")
    for name in ("status", "resume", "pause", "cancel", "worker", "report"):
        sub.add_parser(name).add_argument("task_id")
    dg = sub.add_parser("delegate", help="start a subagent for a parent session (scripted scenarios)")
    dg.add_argument("--parent", default="main")
    dg.add_argument("--kind", choices=["deep", "exhaustive"], required=True)
    dg.add_argument("--assignment", required=True)
    dg.add_argument("--folder")
    dg.add_argument("--set", action="append", default=[])
    sub.add_parser("tasks")
    sub.add_parser("levels")
    sub.add_parser("manifest")
    lm = sub.add_parser("limits")
    lm.add_argument("task_id")
    lm.add_argument("--set", action="append", default=[])
    args = ap.parse_args(argv)

    root = _root(args)
    from harness.cli import print_status
    from harness.report import write_report
    from harness.runner import open_store, run_task
    from organizer.config import load_settings

    from . import profiles  # noqa: F401  (registers the Lab 3 agent profiles)
    from . import subtasks

    def run(task_id, message=None, auto=True):
        st = open_store(root)
        st.close()
        return asyncio.run(run_task(root=root, task_id=task_id, settings=load_settings(), traces_dir=_traces(),
                                    user_message=message, auto_continue=auto))

    if args.cmd == "prepare":
        src = PROJECT_ROOT / "fixtures" / "corpus" / "input"
        if args.fresh and root.exists():
            dest = root.with_name(root.name + "-old")
            k = 1
            while dest.exists():
                k += 1
                dest = root.with_name(f"{root.name}-old{k}")
            shutil.move(str(root), str(dest))
            print(f"previous workspace moved to {dest}")
        (root / "input").mkdir(parents=True, exist_ok=True)
        (root / "data").mkdir(parents=True, exist_ok=True)
        n = 0
        for f in src.rglob("*"):
            if f.is_file():
                d = root / "input" / f.relative_to(src)
                if not d.exists():
                    d.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, d)
                    n += 1
        print(f"copied {n} files into {root / 'input'}")
        return

    store = open_store(root)
    if args.cmd == "ingest":
        folder = args.folder.replace("\\", "/").strip("/").removeprefix("workspace/")
        if not (root / folder).resolve().is_relative_to(root) or not (root / folder).is_dir():
            sys.exit(f"--folder must be an existing folder inside the workspace ({root}); copy new files there first")
        tid = args.task_id or ("ingest-" + folder.replace("/", "-"))
        t = store.get_task(tid)
        if t is None:
            lim = subtasks.kind_limits("ingest").with_overrides(args.set)
            goal = (f"Organize and ingest every file in '{folder}' into the L0/L1/L2 corpus and Elasticsearch. "
                    + (args.goal or "Organize by technical topic, reusing existing data/ folders."))
            t = store.create_task(task_id=tid, kind="ingest", goal=goal, constraints=[
                                      "Classify by content; never delete files.",
                                      "Every non-empty document gets L1 (summary + sections) and indexed L2."],
                                  documents=[folder], root=str(root), limits=lim, search_provider=None,
                                  corpus_id="lab3-corpus")
            print(f"created ingestion task {tid} for folder {folder}")
        elif t["status"] == "completed":
            # repeated ingestion of the same folder: only new files are processed (unchanged ones are skipped)
            store.set_status(tid, "paused", "re-run requested")
            print(f"re-running {tid} (completed before; unchanged documents are skipped)")
        store.close()
        if not args.no_run:
            run(tid)
        return
    if args.cmd in ("chat", "ask"):
        sid = args.session
        if store.get_task(sid) is None:
            store.create_task(task_id=sid, kind="main", goal="Conversational assistant over the corpus.",
                              constraints=[], documents=[], root=str(root), limits=subtasks.kind_limits("main"),
                              search_provider=None, corpus_id="lab3-corpus")
        store.close()
        if args.cmd == "ask":
            run(sid, message=args.message, auto=False)
            return
        print(f"session {sid}. Commands: /tasks  /result TASK  /status TASK  /exit")
        while True:
            try:
                line = input("you> ").strip()
            except (EOFError, KeyboardInterrupt):
                break
            if not line:
                continue
            if line in ("/exit", "/quit"):
                break
            st = open_store(root)
            if line == "/tasks":
                for t in st.children(sid):
                    print(json.dumps(subtasks.progress(st, t["task_id"])))
            elif line.startswith("/result "):
                t = st.get_task(line.split()[1])
                print(json.dumps(t.get("result") if t else None, indent=2, ensure_ascii=False)[:6000])
            elif line.startswith("/status "):
                print_status(st, line.split()[1])
            else:
                st.close()
                try:
                    run(sid, message=line, auto=False)
                except KeyboardInterrupt:
                    print("(interrupted)")
        return
    if args.cmd == "delegate":
        if store.get_task(args.parent) is None:
            sys.exit(f"unknown parent session {args.parent}")
        ov = dict(s.split("=", 1) for s in args.set)
        r = subtasks.launch(store, root=root, traces_dir=_traces(), parent_id=args.parent, kind=args.kind,
                            assignment=args.assignment, folder=args.folder, overrides=ov)
        print(json.dumps(r, indent=2))
        return
    if args.cmd == "worker":
        store.close()
        run(args.task_id)
        return
    if args.cmd == "resume":
        t = store.get_task(args.task_id)
        if not t:
            sys.exit(f"unknown task {args.task_id}")
        if t["status"] in ("completed", "cancelled"):
            sys.exit(f"task is {t['status']}; nothing to resume")
        store.close()
        run(args.task_id)
        return
    if args.cmd in ("pause", "cancel"):
        ids = [args.task_id] + [c["task_id"] for c in store.children(args.task_id)]
        for tid in ids:
            t = store.get_task(tid)
            if not t:
                sys.exit(f"unknown task {tid}")
            if t["status"] == "running":
                store.set_control(tid, args.cmd)
                print(f"{tid}: {args.cmd} requested (the running process stops within ~1 s)")
            elif args.cmd == "cancel" and t["status"] in ("queued", "paused", "failed", "idle"):
                store.set_status(tid, "cancelled", "cancelled by user while not running")
                print(f"{tid}: cancelled")
        return
    if args.cmd == "status":
        print_status(store, args.task_id)
        t = store.get_task(args.task_id)
        if t.get("result"):
            print("  result: " + json.dumps({k: t["result"][k] for k in ("status", "coverage") if k in t["result"]}))
        return
    if args.cmd == "report":
        t = store.get_task(args.task_id)
        print(write_report(store, root, args.task_id, "final" if t["status"] == "completed" else "partial"))
        return
    if args.cmd == "tasks":
        for t in store.list_tasks():
            u = store.usage(t["task_id"])
            print(f"{t['task_id']:<28} {t['kind']:<10} {t['status']:<10} parent={t['parent_task_id'] or '-':<14} "
                  f"calls={u['llm_calls']:<4} tokens={store.total_tokens(t['task_id']):<9} "
                  f"{(t['stop_reason'] or '')[:50]}")
        return
    if args.cmd == "limits":
        lim = store.limits(args.task_id).with_overrides(args.set)
        store.set_limits(args.task_id, lim)
        print_status(store, args.task_id)
        return
    if args.cmd == "levels":
        from organizer.catalog import Catalog
        from organizer.workspace import Workspace

        from .config import load_nav_config
        from .es_index import LevelIndex
        from .levels import Levels
        ws = Workspace(root)
        lvs = Levels(ws, Catalog(ws))
        l0 = lvs.write_l0()
        idx = LevelIndex(load_nav_config())
        idx.sync_l0(lvs)
        print(json.dumps({"documents": l0["documents"], "fragments": l0["fragments"], "folders": l0["folders"],
                          "es": idx.counts(),
                          "status": {s: sum(1 for r in l0["records"] if r["l1_status"] == s)
                                     for s in ("built", "not_built", "stale", "empty")}}, indent=2))
        return
    if args.cmd == "manifest":
        from organizer.catalog import Catalog
        from organizer.workspace import Workspace
        ws = Workspace(root)
        docs = sorted(Catalog(ws).documents(), key=lambda d: d["current_path"])
        man = {"corpus_id": "lab3-corpus", "documents": [
            {"document_id": d["document_id"], "path": d["current_path"], "original_path": d["original_path"],
             "title": d["title"], "content_hash": d["content_hash"], "size_bytes": d["size_bytes"]} for d in docs]}
        out = PROJECT_ROOT / "fixtures" / "MANIFEST.json"
        out.write_text(json.dumps(man, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"froze {len(docs)} documents -> {out}")
        return


if __name__ == "__main__":
    main()
