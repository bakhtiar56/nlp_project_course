"""New-file detector for workspace/input (Temporal does not watch the filesystem; this does).

Every scan_interval_s seconds:
  1. list files in input/ (hidden files and *.tmp / *.part / *.crdownload / *.partial are ignored:
     writers create those and rename them when done);
  2. a file is COMPLETE when its (size, mtime) is unchanged for `stable_scans` consecutive scans
     and it can be opened - a file still being written is never read;
  3. complete files whose content is already in the catalog (same sha256) are moved to
     inbox/_duplicates/ (kept, never re-ingested, logged); the rest form one batch:
     batch_id = hash of their content hashes, moved by atomic rename into inbox/<batch_id>/;
  4. IngestWorkflow is started with workflow id ingest-<batch_id> (Temporal rejects a second start
     of a running/completed id -> a repeated event cannot ingest twice).
On start, the detector re-submits every staged batch that is not finished (restart recovery); files
still in input/ are simply picked up by the normal scan.
"""
from __future__ import annotations

import asyncio
import hashlib
import os
import time
from pathlib import Path

from temporalio.client import Client
from temporalio.common import WorkflowIDReusePolicy
from temporalio.exceptions import WorkflowAlreadyStartedError

from organizer.catalog import Catalog
from organizer.workspace import Workspace, file_hash

from .config import AutoConfig, load_auto_config
from .state import AutoState

IGNORED_SUFFIXES = (".tmp", ".part", ".crdownload", ".partial", ".swp")


def candidates(input_dir: Path) -> dict[str, tuple[int, int]]:
    out = {}
    for p in sorted(input_dir.rglob("*")):
        if not p.is_file() or p.name.startswith(".") or p.name.endswith(IGNORED_SUFFIXES):
            continue
        st = p.stat()
        out[p.relative_to(input_dir).as_posix()] = (st.st_size, st.st_mtime_ns)
    return out


def ingest_workflow_id(cfg: AutoConfig, batch_id: str) -> str:
    """ingest-<workspace tag>-<batch>: batch ids are content hashes, so without the workspace tag two
    workspaces (or a test run) ingesting the same file would collide in the shared namespace."""
    tag = hashlib.sha256(str(cfg.root).lower().encode()).hexdigest()[:6]
    return f"ingest-{tag}-{batch_id}"


async def start_ingest(client: Client, cfg: AutoConfig, state: AutoState, batch_id: str, reason: str) -> str:
    from .workflows import IngestWorkflow
    wid = ingest_workflow_id(cfg, batch_id)
    state.x("UPDATE batches SET workflow_id=? WHERE batch_id=?", wid, batch_id)
    try:
        h = await client.start_workflow(IngestWorkflow.run, batch_id, id=wid, task_queue=cfg.task_queue,
                                        id_reuse_policy=WorkflowIDReusePolicy.ALLOW_DUPLICATE_FAILED_ONLY)
        state.log("workflow_started", batch_id=batch_id, workflow_id=wid, run_id=h.result_run_id, reason=reason)
        print(f"[detector] started {wid} ({reason})", flush=True)
        return "started"
    except WorkflowAlreadyStartedError:
        b = state.batch(batch_id)
        if b and b["status"] in ("partial", "incomplete", "failed"):
            # a completed run that left files unindexed: start it again
            desc = await client.get_workflow_handle(wid).describe()
            if desc.status.name != "RUNNING":
                h = await client.start_workflow(IngestWorkflow.run, batch_id, id=wid, task_queue=cfg.task_queue,
                                                id_reuse_policy=WorkflowIDReusePolicy.ALLOW_DUPLICATE)
                state.log("workflow_restarted", batch_id=batch_id, workflow_id=wid, run_id=h.result_run_id,
                          reason=reason, previous_status=b["status"])
                print(f"[detector] restarted {wid} (batch was {b['status']}; {reason})", flush=True)
                return "restarted"
        state.log("duplicate_event_ignored", batch_id=batch_id, workflow_id=wid, reason=reason)
        print(f"[detector] {wid} already started/completed -> duplicate event ignored ({reason})", flush=True)
        return "duplicate"


class Detector:
    def __init__(self, cfg: AutoConfig, client: Client):
        self.cfg, self.client = cfg, client
        self.state = AutoState(cfg.state_db)
        self.ws = Workspace(cfg.root)
        self.seen: dict[str, tuple[tuple[int, int], int]] = {}   # path -> (signature, stable count)

    async def recover(self):
        for b in self.state.batches():
            if b["status"] not in ("indexed",):
                await start_ingest(self.client, self.cfg, self.state, b["batch_id"], "restart recovery")

    def stable_files(self) -> list[str]:
        cur = candidates(self.ws.input_dir)
        ready = []
        for rel, sig in cur.items():
            prev = self.seen.get(rel)
            count = prev[1] + 1 if prev and prev[0] == sig else 0
            self.seen[rel] = (sig, count)
            if count >= self.cfg.stable_scans - 1:
                try:
                    with open(self.ws.input_dir / rel, "rb"):
                        ready.append(rel)
                except OSError:
                    pass
        for rel in list(self.seen):
            if rel not in cur:
                del self.seen[rel]
        return ready

    async def scan_once(self) -> dict:
        ready = self.stable_files()
        if not ready:
            return {"ready": 0}
        cat = Catalog(self.ws)
        known = {d["content_hash"]: d for d in cat.documents()}
        for r in self.state.q("SELECT * FROM files WHERE status IN ('staged', 'indexed')"):
            known.setdefault(r["content_hash"], {"document_id": f"(batch {r['batch_id']})",
                                                 "current_path": f"inbox/{r['batch_id']}/{r['path']}"})
        new, dups = [], []
        for rel in ready:
            p = self.ws.input_dir / rel
            h = file_hash(p)
            (dups if h in known else new).append((rel, h))
        for rel, h in dups:
            dest = self.cfg.inbox / "_duplicates" / f"{int(time.time())}_{Path(rel).name}"
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.replace(self.ws.input_dir / rel, dest)
            self.state.set_file(rel, h, None, "duplicate", f"same content as {known[h]['document_id']} "
                                f"({known[h]['current_path']}); kept at {dest.relative_to(self.cfg.root).as_posix()}")
            self.state.log("duplicate_file", file=rel, document_id=known[h]["document_id"])
            print(f"[detector] {rel}: duplicate of {known[h]['document_id']} -> inbox/_duplicates (not re-ingested)",
                  flush=True)
            self.seen.pop(rel, None)
        if not new:
            return {"ready": len(ready), "duplicates": len(dups)}
        new.sort()
        batch_id = "b" + hashlib.sha256("|".join(h for _, h in new).encode()).hexdigest()[:10]
        folder = f"inbox/{batch_id}"
        files = []
        for rel, h in new:
            dest = self.cfg.root / folder / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.replace(self.ws.input_dir / rel, dest)        # atomic rename within the workspace
            files.append({"name": rel, "content_hash": h})
            self.state.set_file(rel, h, batch_id, "staged")
            self.seen.pop(rel, None)
        self.state.add_batch(batch_id, folder, files, ingest_workflow_id(self.cfg, batch_id), f"auto-ingest-{batch_id}")
        print(f"[detector] batch {batch_id}: {[f['name'] for f in files]} -> {folder}", flush=True)
        r = await start_ingest(self.client, self.cfg, self.state, batch_id, "new files")
        return {"ready": len(ready), "batch": batch_id, "files": len(files), "workflow": r}

    async def run(self, once: bool = False):
        self.ws.input_dir.mkdir(parents=True, exist_ok=True)
        await self.recover()
        print(f"[detector] watching {self.ws.input_dir} every {self.cfg.scan_interval_s}s "
              f"(stable after {self.cfg.stable_scans} scans)", flush=True)
        while True:
            try:
                await self.scan_once()
            except Exception as exc:  # noqa: BLE001 - keep watching
                self.state.log("detector_error", error=repr(exc)[:300])
                print(f"[detector] error: {exc!r}", flush=True)
            if once:
                return
            await asyncio.sleep(self.cfg.scan_interval_s)


async def main():
    cfg = load_auto_config()
    client = await Client.connect(cfg.temporal_address, namespace=cfg.namespace)
    await Detector(cfg, client).run()
