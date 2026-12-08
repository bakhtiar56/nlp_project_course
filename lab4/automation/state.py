"""Durable automation state (SQLite next to the harness state): batches and reports.

Temporal history carries only ids and small metadata; this table is the human-readable registry
(processing status per batch / file, report history) and the idempotency record for side effects.
"""
from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS batches (
  batch_id TEXT PRIMARY KEY, folder TEXT, files TEXT, status TEXT, workflow_id TEXT, task_id TEXT,
  result TEXT, events INTEGER DEFAULT 1, created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS files (
  path TEXT PRIMARY KEY, content_hash TEXT, batch_id TEXT, status TEXT, note TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS reports (
  run_id TEXT PRIMARY KEY, workflow_id TEXT, path TEXT, document_id TEXT, status TEXT, task_id TEXT,
  scope_documents INTEGER, topics INTEGER, publish_attempts INTEGER DEFAULT 0, content_hash TEXT,
  created_at TEXT, updated_at TEXT);
CREATE TABLE IF NOT EXISTS log (
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, kind TEXT, data TEXT);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


class AutoState:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self.c = sqlite3.connect(str(path), check_same_thread=False, timeout=30, isolation_level=None)
        self.c.row_factory = sqlite3.Row
        self.c.execute("PRAGMA journal_mode=WAL")
        self.c.executescript(SCHEMA)

    def q(self, sql, *a):
        with self._lock:
            return [dict(r) for r in self.c.execute(sql, a).fetchall()]

    def x(self, sql, *a):
        with self._lock:
            self.c.execute(sql, a)

    def log(self, kind: str, **data):
        self.x("INSERT INTO log(ts, kind, data) VALUES(?,?,?)", now_iso(), kind, json.dumps(data, default=str))

    # batches
    def batch(self, batch_id):
        r = self.q("SELECT * FROM batches WHERE batch_id=?", batch_id)
        if r:
            r[0]["files"] = json.loads(r[0]["files"] or "[]")
            r[0]["result"] = json.loads(r[0]["result"]) if r[0]["result"] else None
        return r[0] if r else None

    def add_batch(self, batch_id, folder, files, workflow_id, task_id):
        if self.batch(batch_id):
            self.x("UPDATE batches SET events=events+1, updated_at=? WHERE batch_id=?", now_iso(), batch_id)
            return False
        self.x("INSERT INTO batches(batch_id, folder, files, status, workflow_id, task_id, created_at, updated_at)"
               " VALUES(?,?,?,?,?,?,?,?)", batch_id, folder, json.dumps(files), "staged", workflow_id, task_id,
               now_iso(), now_iso())
        return True

    def set_batch(self, batch_id, status, result=None):
        self.x("UPDATE batches SET status=?, result=COALESCE(?, result), updated_at=? WHERE batch_id=?", status,
               json.dumps(result, default=str) if result is not None else None, now_iso(), batch_id)

    def batches(self):
        return [self.batch(r["batch_id"]) for r in self.q("SELECT batch_id FROM batches ORDER BY created_at")]

    def set_file(self, path, content_hash, batch_id, status, note=""):
        self.x("INSERT OR REPLACE INTO files(path, content_hash, batch_id, status, note, updated_at) "
               "VALUES(?,?,?,?,?,?)", path, content_hash, batch_id, status, note, now_iso())

    # reports
    def report(self, run_id):
        r = self.q("SELECT * FROM reports WHERE run_id=?", run_id)
        return r[0] if r else None

    def upsert_report(self, run_id, **cols):
        if not self.report(run_id):
            self.x("INSERT INTO reports(run_id, created_at, updated_at) VALUES(?,?,?)", run_id, now_iso(), now_iso())
        cols["updated_at"] = now_iso()
        sets = ", ".join(f"{k}=?" for k in cols)
        self.x(f"UPDATE reports SET {sets} WHERE run_id=?", *cols.values(), run_id)

    def reports(self):
        return self.q("SELECT * FROM reports ORDER BY created_at")
