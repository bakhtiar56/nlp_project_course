"""Lab 4 command line (Temporal automation on top of Labs 1-3).

  python -m automation.cli worker                      Temporal Worker (workflows + activities)
  python -m automation.cli detector                    new-file detector for workspace/input
  python -m automation.cli schedule create [--every 10m]   Temporal Schedule for the topic report (overlap: SKIP)
  python -m automation.cli schedule describe|pause|unpause|trigger|delete
  python -m automation.cli status                      batches, files, reports, recent workflows
  python -m automation.cli reports                     report history from L0 (levels/reports.json)
  python -m automation.cli open-latest                 open the latest report via L0 -> L1 -> L2
  python -m automation.cli replay-event BATCH_ID       re-send the ingestion event for a batch (duplicate test)
  python -m automation.cli prepare [--fresh]           empty workspace (+ index setup); corpus arrives through input/
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
from datetime import timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


async def _client(cfg):
    from temporalio.client import Client
    return await Client.connect(cfg.temporal_address, namespace=cfg.namespace)


async def run_worker(cfg):
    from temporalio.worker import Worker

    from .activities import ALL_ACTIVITIES
    from .workflows import IngestWorkflow, TopicReportWorkflow
    client = await _client(cfg)
    pid_file = cfg.root / "automation" / "worker.pid"
    pid_file.parent.mkdir(parents=True, exist_ok=True)
    pid_file.write_text(str(os.getpid()))
    print(f"[worker] pid {os.getpid()} task_queue={cfg.task_queue} temporal={cfg.temporal_address}", flush=True)
    async with Worker(client, task_queue=cfg.task_queue, workflows=[IngestWorkflow, TopicReportWorkflow],
                      activities=ALL_ACTIVITIES, max_concurrent_activities=2,
                      graceful_shutdown_timeout=timedelta(seconds=30)):
        await asyncio.Event().wait()


async def schedule_cmd(cfg, action: str, every: str | None):
    from temporalio.client import (Schedule, ScheduleActionStartWorkflow, ScheduleIntervalSpec,
                                   ScheduleOverlapPolicy, SchedulePolicy, ScheduleSpec, ScheduleState)

    from .config import parse_every
    from .workflows import TopicReportWorkflow
    client = await _client(cfg)
    h = client.get_schedule_handle(cfg.schedule_id)
    if action == "create":
        secs = parse_every(every or cfg.schedule_every)
        await client.create_schedule(cfg.schedule_id, Schedule(
            action=ScheduleActionStartWorkflow(TopicReportWorkflow.run, id=cfg.schedule_id, task_queue=cfg.task_queue),
            spec=ScheduleSpec(intervals=[ScheduleIntervalSpec(every=timedelta(seconds=secs))]),
            # a period whose predecessor is still running is skipped (no overlapping reports)
            policy=SchedulePolicy(overlap=ScheduleOverlapPolicy.SKIP, catchup_window=timedelta(minutes=1)),
            state=ScheduleState(note="Lab 4 corpus topic report")))
        print(f"schedule {cfg.schedule_id} created: every {secs}s, overlap=SKIP")
    elif action == "describe":
        d = await h.describe()
        info = d.info
        print(json.dumps({"id": cfg.schedule_id, "paused": d.schedule.state.paused,
                          "every_s": [i.every.total_seconds() for i in d.schedule.spec.intervals],
                          "overlap": d.schedule.policy.overlap.name, "num_actions": info.num_actions,
                          "skipped_overlap": info.num_actions_skipped_overlap,
                          "recent": [{"scheduled": str(a.scheduled_at), "workflow_id": a.action.workflow_id}
                                     for a in info.recent_actions],
                          "running": [a.workflow_id for a in info.running_actions],
                          "next": [str(t) for t in info.next_action_times[:3]]}, indent=2))
    elif action == "pause":
        await h.pause(note="paused from CLI")
        print("paused")
    elif action == "unpause":
        await h.unpause(note="unpaused from CLI")
        print("unpaused")
    elif action == "trigger":
        await h.trigger()
        print("triggered one run now")
    elif action == "delete":
        await h.delete()
        print("deleted")


async def replay_event(cfg, batch_id):
    from .detector import start_ingest
    from .state import AutoState
    print(await start_ingest(await _client(cfg), cfg, AutoState(cfg.state_db), batch_id, "replayed event (CLI)"))


async def workflows_list(cfg, n=12):
    client = await _client(cfg)
    out = []
    async for w in client.list_workflows(page_size=n):
        out.append({"workflow_id": w.id, "run_id": w.run_id, "type": w.workflow_type, "status": w.status.name,
                    "start": str(w.start_time)[:19], "close": str(w.close_time)[:19] if w.close_time else None})
        if len(out) >= n:
            break
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="automation")
    ap.add_argument("--root")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("worker")
    d = sub.add_parser("detector")
    d.add_argument("--once", action="store_true")
    s = sub.add_parser("schedule")
    s.add_argument("action", choices=["create", "describe", "pause", "unpause", "trigger", "delete"])
    s.add_argument("--every")
    sub.add_parser("status")
    sub.add_parser("reports")
    sub.add_parser("open-latest")
    r = sub.add_parser("replay-event")
    r.add_argument("batch_id")
    p = sub.add_parser("prepare")
    p.add_argument("--fresh", action="store_true")
    a = ap.parse_args(argv)
    if a.root:
        os.environ["WORKSPACE_DIR"] = str(Path(a.root).resolve())
    os.environ.setdefault("WORKSPACE_DIR", str(PROJECT_ROOT / "workspace"))
    from .config import load_auto_config
    cfg = load_auto_config()

    if a.cmd == "worker":
        asyncio.run(run_worker(cfg))
    elif a.cmd == "detector":
        from .detector import Detector

        async def go():
            await Detector(cfg, await _client(cfg)).run(once=a.once)
        asyncio.run(go())
    elif a.cmd == "schedule":
        asyncio.run(schedule_cmd(cfg, a.action, a.every))
    elif a.cmd == "replay-event":
        asyncio.run(replay_event(cfg, a.batch_id))
    elif a.cmd == "prepare":
        if a.fresh and cfg.root.exists():
            k, dest = 1, cfg.root.with_name(cfg.root.name + "-old")
            while dest.exists():
                k += 1
                dest = cfg.root.with_name(f"{cfg.root.name}-old{k}")
            shutil.move(str(cfg.root), str(dest))
            print(f"previous workspace moved to {dest}")
        for sub_ in ("input", "data", "inbox", "automation"):
            (cfg.root / sub_).mkdir(parents=True, exist_ok=True)
        from navsearch.config import load_nav_config
        from navsearch.es_index import LevelIndex
        li = LevelIndex(load_nav_config())
        if a.fresh:
            li.drop()
        print("indices:", li.ensure(), li.counts())
    elif a.cmd in ("status", "reports", "open-latest"):
        from navsearch.levels import Levels
        from organizer.catalog import Catalog
        from organizer.workspace import Workspace

        from .state import AutoState
        ws = Workspace(cfg.root)
        lv = Levels(ws, Catalog(ws))
        if a.cmd == "reports":
            print(json.dumps(lv.reports_index(), indent=2))
        elif a.cmd == "open-latest":
            from navsearch.config import load_nav_config
            from navsearch.es_index import LevelIndex
            l0 = lv.write_l0()
            latest = l0["reports"]["latest"]
            if not latest:
                sys.exit("no report registered at L0 yet")
            rec = next(r for r in l0["records"] if r["document_id"] == latest["document_id"])
            l1 = lv.load_l1(rec["document_id"])
            es = LevelIndex(load_nav_config()).get("l0", rec["document_id"])
            print(f"L0 latest report -> {rec['document_id']} {rec['path']} (kind={rec['kind']}, ES l0 record: "
                  f"{'yes' if es else 'no'})")
            print(f"L1 -> {l1['title']}: " + "; ".join(f"{s['section_id']} {s['title']}" for s in l1["sections"][:12]))
            frags = lv.load_fragments(rec["document_id"])
            print(f"L2 -> {frags[0]['fragment_id']} lines {frags[0]['start_line']}-{frags[0]['end_line']}:\n"
                  + frags[0]["text"])
        else:
            st = AutoState(cfg.state_db)
            print(json.dumps({
                "batches": [{k: b[k] for k in ("batch_id", "status", "workflow_id", "task_id", "events")}
                            | {"files": [f["name"] for f in b["files"]]} for b in st.batches()],
                "files": st.q("SELECT path, status, batch_id, note FROM files ORDER BY updated_at"),
                "reports": st.reports(),
                "workflows": asyncio.run(workflows_list(cfg)),
                "l0": {k: v for k, v in lv.write_l0().items() if k in ("documents", "fragments", "folders")},
            }, indent=2, default=str))


if __name__ == "__main__":
    main()
