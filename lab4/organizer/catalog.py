"""Document catalog (workspace/catalog.json): stable IDs, current paths, indexing status."""
from __future__ import annotations

import json
import os
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path

from .workspace import Workspace, file_hash, read_text_utf8, ToolError

INDEXING_STATUSES = ("not_indexed", "indexed", "error", "skipped_empty")
SYNC_STATUSES = ("ok", "pending")


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def guess_title(text: str, fallback: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if not s:
            continue
        s = re.sub(r"^#+\s*", "", s)
        return s[:120]
    return fallback


class Catalog:
    """JSON catalog. Read-modify-write on every operation so manual edits are never lost."""

    def __init__(self, ws: Workspace):
        self.ws = ws
        self.path = ws.catalog_path

    # persistence
    def load(self) -> dict:
        if not self.path.exists():
            return {"schema_version": 1, "documents": []}
        return json.loads(self.path.read_text(encoding="utf-8"))

    def save(self, data: dict) -> None:
        data["documents"].sort(key=lambda d: d["current_path"])
        data["updated_at"] = now_iso()
        tmp = self.path.with_name(f".catalog.{uuid.uuid4().hex}.tmp")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)

    # queries
    def documents(self) -> list[dict]:
        return self.load()["documents"]

    def find(self, key: str) -> dict | None:
        """Find by document_id or by current_path (workspace-relative)."""
        key = (key or "").strip().replace("\\", "/")
        if key.startswith("workspace/"):
            key = key[len("workspace/"):]
        for d in self.documents():
            if d["document_id"] == key or d["current_path"] == key:
                return d
        return None

    def by_hash(self, content_hash: str) -> list[dict]:
        return [d for d in self.documents() if d["content_hash"] == content_hash]

    @staticmethod
    def new_id(content_hash: str, data: dict) -> str:
        """Lab 3: deterministic, stable document_id derived from the content hash at first cataloguing
        (doc-<10 hex>), so a fresh run of the same corpus yields the same ids (frozen manifest).
        Identical contents get a -2, -3 suffix. The id never changes afterwards (moves keep it)."""
        base = "doc-" + content_hash.split(":")[-1][:10]
        used = {d["document_id"] for d in data["documents"]}
        cand, k = base, 2
        while cand in used:
            cand, k = f"{base}-{k}", k + 1
        return cand

    # mutations
    def _mutate(self, document_id: str, fn) -> dict:
        data = self.load()
        for d in data["documents"]:
            if d["document_id"] == document_id:
                fn(d)
                d["updated_at"] = now_iso()
                self.save(data)
                return d
        raise ToolError("NOT_IN_CATALOG", f"No catalog document with id {document_id}.")

    def register_move(self, old_rel: str, new_path: Path, category: str) -> tuple[dict, bool]:
        """Create or update the catalog entry for a moved file. Returns (entry, created)."""
        new_rel = self.ws.rel(new_path)
        data = self.load()
        entry = next((d for d in data["documents"] if d["current_path"] == old_rel), None)
        created = entry is None
        content_hash = file_hash(new_path)
        size = new_path.stat().st_size
        if created:
            try:
                text = read_text_utf8(new_path)
            except ToolError:
                text = ""
            entry = {
                "document_id": self.new_id(content_hash, data),
                "original_path": old_rel,
                "current_path": new_rel,
                "title": guess_title(text, new_path.stem) if size else new_path.stem,
                "category": category,
                "content_hash": content_hash,
                "size_bytes": size,
                "line_count": len(text.splitlines()),
                "indexing_status": "skipped_empty" if size == 0 else "not_indexed",
                "es_sync": "ok",
                "excerpt_count": 0,
                "notes": "Empty file (0 bytes): kept in the catalog, nothing to index." if size == 0 else "",
                "path_history": [old_rel],
                "created_at": now_iso(),
                "updated_at": now_iso(),
                "last_indexed_at": None,
                "last_error": None,
            }
            data["documents"].append(entry)
        else:
            if entry["content_hash"] != content_hash:
                # Contents must be preserved by moves; this would indicate external editing.
                entry["notes"] = (entry.get("notes") or "") + " [content changed outside the organizer]"
                entry["content_hash"] = content_hash
            entry.setdefault("path_history", []).append(old_rel)
            entry["current_path"] = new_rel
            entry["category"] = category
            if entry["indexing_status"] == "indexed" or entry.get("excerpt_count", 0) > 0:
                # Elasticsearch still holds the old path until update_document_path runs.
                entry["es_sync"] = "pending"
            entry["updated_at"] = now_iso()
        self.save(data)
        return entry, created

    def register_external(self, new_path: Path, category: str, origin: str, title: str,
                          notes: str = "") -> tuple[dict, bool]:
        """Lab 2: register a document the harness wrote into data/ (e.g. a fetched web page).
        Same schema as moved documents; original_path holds the origin (URL). Idempotent by path:
        re-registering an unchanged file changes nothing."""
        rel = self.ws.rel(new_path)
        data = self.load()
        entry = next((d for d in data["documents"] if d["current_path"] == rel), None)
        h, size = file_hash(new_path), new_path.stat().st_size
        text = read_text_utf8(new_path)
        if entry is None:
            entry = {
                "document_id": self.new_id(h, data), "original_path": origin, "current_path": rel,
                "title": title[:120] or new_path.stem, "category": category, "content_hash": h,
                "size_bytes": size, "line_count": len(text.splitlines()),
                "indexing_status": "skipped_empty" if size == 0 else "not_indexed", "es_sync": "ok",
                "excerpt_count": 0, "notes": notes, "path_history": [], "created_at": now_iso(),
                "updated_at": now_iso(), "last_indexed_at": None, "last_error": None,
            }
            data["documents"].append(entry)
            self.save(data)
            return entry, True
        if entry["content_hash"] != h:
            entry.update(content_hash=h, size_bytes=size, line_count=len(text.splitlines()),
                         updated_at=now_iso())
            if entry["indexing_status"] == "indexed":
                entry["indexing_status"] = "not_indexed"
                entry["notes"] = (entry.get("notes") or "") + " [content changed: re-index needed]"
            self.save(data)
        return entry, False

    def update_metadata(self, document_id: str, title=None, category=None, notes=None) -> dict:
        def fn(d):
            if title is not None:
                d["title"] = title
            if category is not None:
                d["category"] = category
            if notes is not None:
                d["notes"] = notes
        return self._mutate(document_id, fn)

    def record_indexing(self, document_id: str, status: str, excerpt_count=None, error=None) -> dict:
        if status not in INDEXING_STATUSES:
            raise ToolError("INVALID_STATUS", f"status must be one of {INDEXING_STATUSES}")

        def fn(d):
            d["indexing_status"] = status
            if status == "indexed":
                d["last_indexed_at"] = now_iso()
                d["last_error"] = None
                d["es_sync"] = "ok"
                d["indexed_hash"] = d["content_hash"]
                if excerpt_count is not None:
                    d["excerpt_count"] = int(excerpt_count)
            elif status == "error":
                d["last_error"] = error or "unknown error"
        return self._mutate(document_id, fn)

    def mark_synced(self, document_id: str, ok: bool, error: str | None = None) -> dict:
        def fn(d):
            if ok:
                d["es_sync"] = "ok"
                d["last_error"] = None
            else:
                d["es_sync"] = "pending"
                d["last_error"] = error or "path sync failed"
        return self._mutate(document_id, fn)
