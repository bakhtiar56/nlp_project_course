"""Durable task state (SQLite, WAL). One file per task root: <root>/.harness/state.db.

Every counter increment and every record is committed immediately, so a crash loses at most
the operation in flight. LangGraph's own checkpoints (message history) live next to it in
<root>/.harness/checkpoints.db and are keyed by the same thread_id.
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .limits import Limits

TASK_STATUSES = ("queued", "running", "idle", "paused", "completed", "failed", "cancelled")
# idle (Lab 3): a conversational main task whose last turn ended normally; it waits for the user.
URL_STATUSES = ("discovered", "selected", "running", "done", "error", "rejected")

COUNTERS = (
    "llm_calls", "llm_failed_calls", "llm_input_tokens", "llm_output_tokens",
    "compaction_calls", "compaction_input_tokens", "compaction_output_tokens", "compactions",
    "tool_calls", "tool_calls_refused", "search_calls", "search_cache_hits",
    "http_requests", "http_retries", "http_redirects", "download_bytes", "fetch_cache_hits",
    "offloaded_outputs", "peak_input_tokens", "wall_seconds",
    "embed_calls", "embed_tokens", "search_rounds", "subtasks_started",
)

# Lab 3: counters that are also charged to every ancestor task, so subagent spending counts toward
# the parent's budget (parent usage is inclusive of its subtasks).
ROLLUP = ("llm_calls", "llm_failed_calls", "llm_input_tokens", "llm_output_tokens", "compaction_calls",
          "compaction_input_tokens", "compaction_output_tokens", "tool_calls", "search_calls",
          "http_requests", "download_bytes", "embed_calls", "embed_tokens")
LIMIT_FOR = {"llm_calls": "max_model_calls", "tool_calls": "max_tool_calls", "search_calls": "max_search_calls",
             "http_requests": "max_http_requests", "download_bytes": "max_download_bytes"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
  task_id TEXT PRIMARY KEY, thread_id TEXT NOT NULL, kind TEXT NOT NULL, goal TEXT NOT NULL,
  constraints TEXT NOT NULL, documents TEXT NOT NULL, root TEXT NOT NULL, status TEXT NOT NULL,
  control TEXT, limits TEXT NOT NULL, search_provider TEXT, plan TEXT, progress TEXT,
  summary TEXT, summary_version INTEGER DEFAULT 0, stop_reason TEXT, loaded_skills TEXT DEFAULT '[]',
  runs INTEGER DEFAULT 0, created_at TEXT, updated_at TEXT, completed_at TEXT);
CREATE TABLE IF NOT EXISTS usage (
  task_id TEXT PRIMARY KEY, data TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS usage_events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT, ts TEXT, kind TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS queries (
  id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT, query TEXT, norm_query TEXT, provider TEXT,
  page INTEGER, results INTEGER, new_urls INTEGER, ts TEXT, result_ids TEXT,
  UNIQUE(task_id, norm_query, provider, page));
CREATE TABLE IF NOT EXISTS urls (
  url_id TEXT, task_id TEXT, url TEXT, norm_url TEXT, title TEXT, snippet TEXT,
  query_id INTEGER, parent_url_id TEXT, depth INTEGER DEFAULT 0, status TEXT, reason TEXT,
  final_url TEXT, http_status INTEGER, attempts INTEGER DEFAULT 0, redirects INTEGER DEFAULT 0,
  bytes INTEGER DEFAULT 0, truncated INTEGER DEFAULT 0, content_hash TEXT, raw_artifact_id TEXT,
  document_path TEXT, document_id TEXT, error TEXT, discovered_at TEXT, updated_at TEXT,
  PRIMARY KEY(task_id, url_id), UNIQUE(task_id, norm_url));
CREATE TABLE IF NOT EXISTS ranges (
  id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT, document_id TEXT, path TEXT,
  content_hash TEXT, start_line INTEGER, end_line INTEGER, start_page INTEGER, end_page INTEGER,
  tool TEXT, ts TEXT);
CREATE TABLE IF NOT EXISTS evidence (
  evidence_id TEXT, task_id TEXT, kind TEXT, claim TEXT, source_path TEXT, document_id TEXT,
  content_hash TEXT, url TEXT, page INTEGER, start_line INTEGER, end_line INTEGER, quote TEXT,
  pinned INTEGER DEFAULT 0, op_key TEXT, created_at TEXT,
  PRIMARY KEY(task_id, evidence_id), UNIQUE(task_id, op_key));
CREATE TABLE IF NOT EXISTS sections (
  task_id TEXT, section_id TEXT, title TEXT, markdown TEXT, ord INTEGER, version INTEGER,
  content_hash TEXT, updated_at TEXT, PRIMARY KEY(task_id, section_id));
CREATE TABLE IF NOT EXISTS artifacts (
  artifact_id TEXT, task_id TEXT, kind TEXT, path TEXT, sha256 TEXT, size INTEGER,
  meta TEXT, created_at TEXT, PRIMARY KEY(task_id, artifact_id));
CREATE TABLE IF NOT EXISTS compactions (
  id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT, ts TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT, ts TEXT, type TEXT, data TEXT);
CREATE TABLE IF NOT EXISTS op_keys (
  task_id TEXT, op_key TEXT, result TEXT, ts TEXT, PRIMARY KEY(task_id, op_key));
CREATE TABLE IF NOT EXISTS scope_items (
  task_id TEXT, item_no INTEGER, fragment_id TEXT, document_id TEXT, path TEXT, start_line INTEGER,
  end_line INTEGER, page_start INTEGER, page_end INTEGER, tokens INTEGER, status TEXT DEFAULT 'pending',
  visited_run INTEGER, visited_at TEXT, PRIMARY KEY(task_id, fragment_id));
CREATE TABLE IF NOT EXISTS traversals (
  task_id TEXT, traversal_id TEXT, tool TEXT, args TEXT, total INTEGER, pages_read INTEGER DEFAULT 0,
  items_read INTEGER DEFAULT 0, next_cursor TEXT, done INTEGER DEFAULT 0, created_at TEXT, updated_at TEXT,
  PRIMARY KEY(task_id, traversal_id));
"""

MIGRATIONS = [  # (table, column, ddl) - applied when missing; old Lab 2 databases keep working
    ("tasks", "parent_task_id", "ALTER TABLE tasks ADD COLUMN parent_task_id TEXT"),
    ("tasks", "corpus_id", "ALTER TABLE tasks ADD COLUMN corpus_id TEXT"),
    ("tasks", "result", "ALTER TABLE tasks ADD COLUMN result TEXT"),
    ("tasks", "meta", "ALTER TABLE tasks ADD COLUMN meta TEXT DEFAULT '{}'"),
    ("tasks", "notified_status", "ALTER TABLE tasks ADD COLUMN notified_status TEXT"),
    ("evidence", "fragment_id", "ALTER TABLE evidence ADD COLUMN fragment_id TEXT"),
]


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def short_hash(*parts) -> str:
    h = hashlib.sha256("|".join(str(p) for p in parts).encode("utf-8")).hexdigest()
    return h[:12]


class TaskStore:
    def __init__(self, db_path: Path):
        self.path = Path(db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self.conn = sqlite3.connect(str(self.path), check_same_thread=False, timeout=30,
                                    isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA synchronous=FULL")
        self.conn.executescript(SCHEMA)
        for table, col, ddl in MIGRATIONS:
            cols = {r[1] for r in self.conn.execute(f"PRAGMA table_info({table})")}
            if col not in cols:
                self.conn.execute(ddl)

    def close(self):
        with self._lock:
            self.conn.close()

    @contextmanager
    def tx(self):
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                yield self.conn
                self.conn.execute("COMMIT")
            except BaseException:
                self.conn.execute("ROLLBACK")
                raise

    def q(self, sql, *args):
        with self._lock:
            return [dict(r) for r in self.conn.execute(sql, args).fetchall()]

    def q1(self, sql, *args):
        rows = self.q(sql, *args)
        return rows[0] if rows else None

    # tasks
    def create_task(self, *, task_id: str | None, kind: str, goal: str, constraints: list[str],
                    documents: list[str], root: str, limits: Limits, search_provider: str | None,
                    parent_task_id: str | None = None, corpus_id: str | None = None,
                    meta: dict | None = None) -> dict:
        task_id = task_id or f"task-{uuid.uuid4().hex[:8]}"
        if self.get_task(task_id):
            raise ValueError(f"task {task_id} already exists")
        with self.tx() as c:
            c.execute("INSERT INTO tasks(task_id, thread_id, kind, goal, constraints, documents, root, status,"
                      " limits, search_provider, plan, progress, created_at, updated_at) "
                      "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (task_id, f"thread-{task_id}", kind, goal, json.dumps(constraints),
                       json.dumps(documents), root, "queued", json.dumps(limits.to_dict()),
                       search_provider, "[]", "{}", now_iso(), now_iso()))
            c.execute("UPDATE tasks SET parent_task_id=?, corpus_id=?, meta=? WHERE task_id=?",
                      (parent_task_id, corpus_id, json.dumps(meta or {}, ensure_ascii=False), task_id))
            c.execute("INSERT INTO usage(task_id, data) VALUES(?,?)",
                      (task_id, json.dumps({k: 0 for k in COUNTERS})))
        self.event(task_id, "task_created", {"kind": kind, "goal": goal})
        return self.get_task(task_id)

    def get_task(self, task_id: str) -> dict | None:
        t = self.q1("SELECT * FROM tasks WHERE task_id=?", task_id)
        if t:
            for k in ("constraints", "documents", "limits", "plan", "progress", "loaded_skills", "meta", "result"):
                t[k] = json.loads(t[k]) if t.get(k) else ([] if k in ("plan", "loaded_skills") else {})
        return t

    def list_tasks(self) -> list[dict]:
        return self.q("SELECT task_id, kind, status, stop_reason, goal, updated_at, parent_task_id FROM tasks "
                      "ORDER BY created_at")

    def children(self, task_id: str) -> list[dict]:
        return [self.get_task(r["task_id"]) for r in
                self.q("SELECT task_id FROM tasks WHERE parent_task_id=? ORDER BY created_at", task_id)]

    def ancestors(self, task_id: str) -> list[str]:
        out, cur = [], self.q1("SELECT parent_task_id p FROM tasks WHERE task_id=?", task_id)
        while cur and cur["p"] and cur["p"] not in out:
            out.append(cur["p"])
            cur = self.q1("SELECT parent_task_id p FROM tasks WHERE task_id=?", cur["p"])
        return out

    def set_result(self, task_id: str, result: dict):
        self._update(task_id, result=json.dumps(result, ensure_ascii=False, default=str))

    def set_meta(self, task_id: str, **kv):
        m = self.get_task(task_id)["meta"] or {}
        m.update(kv)
        self._update(task_id, meta=json.dumps(m, ensure_ascii=False, default=str))

    def set_notified(self, task_id: str, status: str):
        self._update(task_id, notified_status=status)

    def limits(self, task_id: str) -> Limits:
        return Limits.from_dict(self.get_task(task_id)["limits"])

    def set_limits(self, task_id: str, limits: Limits):
        limits.validate()
        self._update(task_id, limits=json.dumps(limits.to_dict()))
        self.event(task_id, "limits_changed", limits.to_dict())

    def _update(self, task_id: str, **cols):
        cols["updated_at"] = now_iso()
        sets = ", ".join(f"{k}=?" for k in cols)
        with self.tx() as c:
            c.execute(f"UPDATE tasks SET {sets} WHERE task_id=?", (*cols.values(), task_id))

    def set_status(self, task_id: str, status: str, reason: str | None = None):
        assert status in TASK_STATUSES, status
        extra = {"completed_at": now_iso()} if status == "completed" else {}
        self._update(task_id, status=status, stop_reason=reason, **extra)
        self.event(task_id, "status", {"status": status, "reason": reason})

    def set_control(self, task_id: str, control: str | None):
        """pause/cancel request from the CLI (possibly another process)."""
        self._update(task_id, control=control)
        self.event(task_id, "control", {"control": control})

    def control(self, task_id: str) -> str | None:
        r = self.q1("SELECT control FROM tasks WHERE task_id=?", task_id)
        return r["control"] if r else None

    def set_plan(self, task_id: str, plan: list):
        self._update(task_id, plan=json.dumps(plan, ensure_ascii=False))

    def set_progress(self, task_id: str, progress: dict):
        self._update(task_id, progress=json.dumps(progress, ensure_ascii=False))

    def set_summary(self, task_id: str, summary: str):
        t = self.get_task(task_id)
        self._update(task_id, summary=summary, summary_version=(t["summary_version"] or 0) + 1)

    def add_loaded_skill(self, task_id: str, name: str):
        t = self.get_task(task_id)
        skills = sorted(set(t["loaded_skills"]) | {name})
        self._update(task_id, loaded_skills=json.dumps(skills))

    def bump_runs(self, task_id: str) -> int:
        t = self.get_task(task_id)
        n = (t["runs"] or 0) + 1
        self._update(task_id, runs=n)
        return n

    # usage
    def usage(self, task_id: str) -> dict:
        r = self.q1("SELECT data FROM usage WHERE task_id=?", task_id)
        d = {k: 0 for k in COUNTERS}
        if r:
            d.update(json.loads(r["data"]))
        return d

    def add_usage(self, task_id: str, **deltas) -> dict:
        ancestors = self.ancestors(task_id)
        with self.tx() as c:
            d = json.loads(c.execute("SELECT data FROM usage WHERE task_id=?", (task_id,)).fetchone()[0])
            for k, v in deltas.items():
                if k == "peak_input_tokens":
                    d[k] = max(d.get(k, 0), v)
                else:
                    d[k] = d.get(k, 0) + v
            c.execute("UPDATE usage SET data=? WHERE task_id=?", (json.dumps(d), task_id))
            for a in ancestors:   # Lab 3: subtask spending counts toward the parent budget
                row = c.execute("SELECT data FROM usage WHERE task_id=?", (a,)).fetchone()
                if row is None:
                    continue
                ad = json.loads(row[0])
                for k, v in deltas.items():
                    if k in ROLLUP:
                        ad[k] = ad.get(k, 0) + v
                c.execute("UPDATE usage SET data=? WHERE task_id=?", (json.dumps(ad), a))
        return d

    def try_consume(self, task_id: str, counter: str, limit: float, amount: float = 1) -> tuple[bool, dict]:
        """Atomically check `counter + amount <= limit` for the task AND every ancestor (each against
        its own limit) and consume in all of them. Returns (ok, usage); on refusal usage carries
        `blocked_by` (the ancestor whose limit would be exceeded)."""
        ancestors = self.ancestors(task_id) if counter in ROLLUP else []
        with self.tx() as c:
            d = json.loads(c.execute("SELECT data FROM usage WHERE task_id=?", (task_id,)).fetchone()[0])
            if d.get(counter, 0) + amount > limit:
                return False, d
            rows = []
            for a in ancestors:
                r = c.execute("SELECT u.data, t.limits FROM usage u JOIN tasks t ON t.task_id=u.task_id "
                              "WHERE u.task_id=?", (a,)).fetchone()
                if r is None:
                    continue
                ad, alim = json.loads(r[0]), json.loads(r[1])
                cap = alim.get(LIMIT_FOR.get(counter, ""), float("inf"))
                if ad.get(counter, 0) + amount > cap:
                    return False, {**d, "blocked_by": a, "parent_used": ad.get(counter, 0), "parent_limit": cap}
                rows.append((a, ad))
            d[counter] = d.get(counter, 0) + amount
            c.execute("UPDATE usage SET data=? WHERE task_id=?", (json.dumps(d), task_id))
            for a, ad in rows:
                ad[counter] = ad.get(counter, 0) + amount
                c.execute("UPDATE usage SET data=? WHERE task_id=?", (json.dumps(ad), a))
            return True, d

    def token_headroom(self, task_id: str) -> tuple[int, str]:
        """Smallest remaining token budget over the task and its ancestors -> (tokens_left, task_id)."""
        best = None
        for t in [task_id, *self.ancestors(task_id)]:
            task = self.q1("SELECT limits FROM tasks WHERE task_id=?", t)
            if not task:
                continue
            left = json.loads(task["limits"])["max_total_tokens"] - self.total_tokens(t)
            if best is None or left < best[0]:
                best = (left, t)
        return best

    def usage_event(self, task_id: str, kind: str, data: dict):
        with self.tx() as c:
            c.execute("INSERT INTO usage_events(task_id, ts, kind, data) VALUES(?,?,?,?)",
                      (task_id, now_iso(), kind, json.dumps(data, ensure_ascii=False)))

    def total_tokens(self, task_id: str) -> int:
        u = self.usage(task_id)
        return (u["llm_input_tokens"] + u["llm_output_tokens"] + u["compaction_input_tokens"]
                + u["compaction_output_tokens"])

    # events / op keys
    def event(self, task_id: str, type_: str, data: dict | None = None):
        with self.tx() as c:
            c.execute("INSERT INTO events(task_id, ts, type, data) VALUES(?,?,?,?)",
                      (task_id, now_iso(), type_, json.dumps(data or {}, ensure_ascii=False, default=str)))

    def get_op(self, task_id: str, op_key: str):
        r = self.q1("SELECT result FROM op_keys WHERE task_id=? AND op_key=?", task_id, op_key)
        return json.loads(r["result"]) if r else None

    def put_op(self, task_id: str, op_key: str, result: dict):
        with self.tx() as c:
            c.execute("INSERT OR REPLACE INTO op_keys(task_id, op_key, result, ts) VALUES(?,?,?,?)",
                      (task_id, op_key, json.dumps(result, ensure_ascii=False), now_iso()))

    # queries / urls
    def find_query(self, task_id, norm_query, provider, page):
        return self.q1("SELECT * FROM queries WHERE task_id=? AND norm_query=? AND provider=? AND page=?",
                       task_id, norm_query, provider, page)

    def add_query(self, task_id, query, norm_query, provider, page, results, new_urls, result_ids) -> int:
        with self.tx() as c:
            cur = c.execute("INSERT INTO queries(task_id, query, norm_query, provider, page, results, new_urls,"
                            " ts, result_ids) VALUES(?,?,?,?,?,?,?,?,?)",
                            (task_id, query, norm_query, provider, page, results, new_urls, now_iso(),
                             json.dumps(result_ids)))
            return cur.lastrowid

    def url_by_norm(self, task_id, norm_url):
        return self.q1("SELECT * FROM urls WHERE task_id=? AND norm_url=?", task_id, norm_url)

    def url(self, task_id, url_id):
        return self.q1("SELECT * FROM urls WHERE task_id=? AND url_id=?", task_id, url_id)

    def add_url(self, task_id, *, url, norm_url, title, snippet, query_id=None, parent_url_id=None,
                depth=0) -> tuple[dict, bool]:
        existing = self.url_by_norm(task_id, norm_url)
        if existing:
            return existing, False
        url_id = "u-" + short_hash(norm_url)[:8]
        with self.tx() as c:
            c.execute("INSERT INTO urls(url_id, task_id, url, norm_url, title, snippet, query_id, parent_url_id,"
                      " depth, status, discovered_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                      (url_id, task_id, url, norm_url, title, snippet, query_id, parent_url_id, depth,
                       "discovered", now_iso(), now_iso()))
        return self.url(task_id, url_id), True

    def update_url(self, task_id, url_id, **cols):
        cols["updated_at"] = now_iso()
        sets = ", ".join(f"{k}=?" for k in cols)
        with self.tx() as c:
            c.execute(f"UPDATE urls SET {sets} WHERE task_id=? AND url_id=?", (*cols.values(), task_id, url_id))

    def queue_counts(self, task_id) -> dict:
        rows = self.q("SELECT status, COUNT(*) n FROM urls WHERE task_id=? GROUP BY status", task_id)
        return {r["status"]: r["n"] for r in rows}

    # ranges / evidence / sections
    def add_range(self, task_id, **kw):
        with self.tx() as c:
            c.execute("INSERT INTO ranges(task_id, document_id, path, content_hash, start_line, end_line,"
                      " start_page, end_page, tool, ts) VALUES(?,?,?,?,?,?,?,?,?,?)",
                      (task_id, kw.get("document_id"), kw["path"], kw.get("content_hash"), kw["start_line"],
                       kw["end_line"], kw.get("start_page"), kw.get("end_page"), kw["tool"], now_iso()))

    def coverage(self, task_id) -> list[dict]:
        """Merged line ranges per document (what has actually been read)."""
        out = []
        for doc in self.q("SELECT DISTINCT path FROM ranges WHERE task_id=?", task_id):
            rs = self.q("SELECT start_line s, end_line e, start_page sp, end_page ep FROM ranges "
                        "WHERE task_id=? AND path=? ORDER BY start_line", task_id, doc["path"])
            merged = []
            for r in rs:
                if merged and r["s"] <= merged[-1][1] + 1:
                    merged[-1][1] = max(merged[-1][1], r["e"])
                else:
                    merged.append([r["s"], r["e"]])
            pages = sorted({p for r in rs if r["sp"] for p in range(r["sp"], (r["ep"] or r["sp"]) + 1)})
            out.append({"path": doc["path"], "line_ranges": merged,
                        "lines_read": sum(e - s + 1 for s, e in merged), "pages_read": len(pages),
                        "pages": pages})
        return out

    # Lab 3: scope registry / traversals
    def scope_init(self, task_id, items: list[dict]) -> int:
        """Freeze the exhaustive scope: one row per L2 fragment. Idempotent (existing rows kept)."""
        with self.tx() as c:
            for i, it in enumerate(items, 1):
                c.execute("INSERT OR IGNORE INTO scope_items(task_id, item_no, fragment_id, document_id, path,"
                          " start_line, end_line, page_start, page_end, tokens) VALUES(?,?,?,?,?,?,?,?,?,?)",
                          (task_id, i, it["fragment_id"], it["document_id"], it["path"], it["start_line"],
                           it["end_line"], it.get("page_start"), it.get("page_end"), it.get("tokens", 0)))
        return self.q1("SELECT COUNT(*) n FROM scope_items WHERE task_id=?", task_id)["n"]

    def scope_items(self, task_id, status: str | None = None) -> list[dict]:
        if status:
            return self.q("SELECT * FROM scope_items WHERE task_id=? AND status=? ORDER BY item_no", task_id, status)
        return self.q("SELECT * FROM scope_items WHERE task_id=? ORDER BY item_no", task_id)

    def scope_mark(self, task_id, fragment_ids: list[str], run_no: int):
        with self.tx() as c:
            for f in fragment_ids:
                c.execute("UPDATE scope_items SET status='visited', visited_run=?, visited_at=? WHERE task_id=? "
                          "AND fragment_id=? AND status='pending'", (run_no, now_iso(), task_id, f))

    def scope_counts(self, task_id) -> dict:
        rows = self.q("SELECT status, COUNT(*) n FROM scope_items WHERE task_id=? GROUP BY status", task_id)
        out = {"total": 0, "visited": 0, "pending": 0}
        for r in rows:
            out[r["status"]] = r["n"]
            out["total"] += r["n"]
        docs = self.q("SELECT document_id, SUM(status='visited') v, COUNT(*) n FROM scope_items WHERE task_id=? "
                      "GROUP BY document_id", task_id)
        out["documents"] = len(docs)
        out["documents_complete"] = sum(1 for d in docs if d["v"] == d["n"])
        return out

    def traversal(self, task_id, traversal_id):
        r = self.q1("SELECT * FROM traversals WHERE task_id=? AND traversal_id=?", task_id, traversal_id)
        if r:
            r["args"] = json.loads(r["args"])
        return r

    def traversal_upsert(self, task_id, traversal_id, tool, args, total, page_items, next_cursor, done):
        with self.tx() as c:
            cur = c.execute("SELECT 1 FROM traversals WHERE task_id=? AND traversal_id=?",
                            (task_id, traversal_id)).fetchone()
            if cur is None:
                c.execute("INSERT INTO traversals(task_id, traversal_id, tool, args, total, pages_read, items_read,"
                          " next_cursor, done, created_at, updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                          (task_id, traversal_id, tool, json.dumps(args), total, 1, page_items, next_cursor,
                           int(done), now_iso(), now_iso()))
            else:
                c.execute("UPDATE traversals SET total=?, pages_read=pages_read+1, items_read=items_read+?,"
                          " next_cursor=?, done=?, updated_at=? WHERE task_id=? AND traversal_id=?",
                          (total, page_items, next_cursor, int(done), now_iso(), task_id, traversal_id))

    def traversals(self, task_id) -> list[dict]:
        return [dict(r, args=json.loads(r["args"])) for r in
                self.q("SELECT * FROM traversals WHERE task_id=? ORDER BY created_at", task_id)]

    def add_evidence(self, task_id, **kw) -> tuple[dict, bool]:
        existing = self.q1("SELECT * FROM evidence WHERE task_id=? AND op_key=?", task_id, kw["op_key"])
        if existing:
            return existing, False
        n = self.q1("SELECT COUNT(*) n FROM evidence WHERE task_id=?", task_id)["n"]
        evidence_id = f"E{n + 1:03d}"
        with self.tx() as c:
            c.execute("INSERT INTO evidence(evidence_id, task_id, kind, claim, source_path, document_id,"
                      " content_hash, url, page, start_line, end_line, quote, pinned, op_key, created_at)"
                      " VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                      (evidence_id, task_id, kw["kind"], kw["claim"], kw["source_path"], kw.get("document_id"),
                       kw.get("content_hash"), kw.get("url"), kw.get("page"), kw["start_line"], kw["end_line"],
                       kw["quote"], int(bool(kw.get("pinned"))), kw["op_key"], now_iso()))
            if kw.get("fragment_id"):
                c.execute("UPDATE evidence SET fragment_id=? WHERE task_id=? AND evidence_id=?",
                          (kw["fragment_id"], task_id, evidence_id))
        return self.q1("SELECT * FROM evidence WHERE task_id=? AND evidence_id=?", task_id, evidence_id), True

    def evidence(self, task_id) -> list[dict]:
        return self.q("SELECT * FROM evidence WHERE task_id=? ORDER BY evidence_id", task_id)

    def upsert_section(self, task_id, section_id, title, markdown) -> tuple[dict, str]:
        h = short_hash(title, markdown)
        cur = self.q1("SELECT * FROM sections WHERE task_id=? AND section_id=?", task_id, section_id)
        if cur and cur["content_hash"] == h:
            return cur, "unchanged"
        with self.tx() as c:
            if cur:
                c.execute("UPDATE sections SET title=?, markdown=?, version=version+1, content_hash=?, updated_at=?"
                          " WHERE task_id=? AND section_id=?", (title, markdown, h, now_iso(), task_id, section_id))
            else:
                n = c.execute("SELECT COUNT(*) FROM sections WHERE task_id=?", (task_id,)).fetchone()[0]
                c.execute("INSERT INTO sections(task_id, section_id, title, markdown, ord, version, content_hash,"
                          " updated_at) VALUES(?,?,?,?,?,?,?,?)",
                          (task_id, section_id, title, markdown, n + 1, 1, h, now_iso()))
        return self.q1("SELECT * FROM sections WHERE task_id=? AND section_id=?", task_id, section_id), \
            ("updated" if cur else "created")

    def sections(self, task_id) -> list[dict]:
        return self.q("SELECT * FROM sections WHERE task_id=? ORDER BY ord", task_id)

    # artifacts / compactions
    def add_artifact(self, task_id, artifact_id, kind, path, sha256, size, meta) -> bool:
        if self.q1("SELECT 1 FROM artifacts WHERE task_id=? AND artifact_id=?", task_id, artifact_id):
            return False
        with self.tx() as c:
            c.execute("INSERT INTO artifacts(artifact_id, task_id, kind, path, sha256, size, meta, created_at)"
                      " VALUES(?,?,?,?,?,?,?,?)",
                      (artifact_id, task_id, kind, path, sha256, size, json.dumps(meta, ensure_ascii=False),
                       now_iso()))
        return True

    def artifact(self, task_id, artifact_id):
        return self.q1("SELECT * FROM artifacts WHERE task_id=? AND artifact_id=?", task_id, artifact_id)

    def add_compaction(self, task_id, data: dict):
        with self.tx() as c:
            c.execute("INSERT INTO compactions(task_id, ts, data) VALUES(?,?,?)",
                      (task_id, now_iso(), json.dumps(data, ensure_ascii=False)))

    def compactions(self, task_id) -> list[dict]:
        return [dict(r, data=json.loads(r["data"])) for r in
                self.q("SELECT * FROM compactions WHERE task_id=? ORDER BY id", task_id)]


def monotonic() -> float:
    return time.monotonic()
