"""Content-addressed artifacts under <root>/.harness/artifacts/<task_id>/.

artifact_id = "art-" + sha256(kind | content)[:16]. Saving the same content twice returns the
same id and writes nothing new (idempotent). Artifacts are read back by line range or searched,
so an offloaded tool output never loses its tail.
"""
from __future__ import annotations

import hashlib
import os
import re
import uuid
from pathlib import Path

from .store import TaskStore

MAX_ARTIFACT_LINES_PER_READ = 120
MAX_ARTIFACT_CHARS_PER_READ = 7_000


class ArtifactStore:
    def __init__(self, root: Path, store: TaskStore, task_id: str):
        self.dir = Path(root) / ".harness" / "artifacts" / task_id
        self.dir.mkdir(parents=True, exist_ok=True)
        self.store = store
        self.task_id = task_id
        self.root = Path(root)

    def save(self, content: str | bytes, kind: str, meta: dict | None = None, ext: str = "txt") -> tuple[str, bool]:
        data = content.encode("utf-8") if isinstance(content, str) else content
        digest = hashlib.sha256(kind.encode() + b"|" + data).hexdigest()
        artifact_id = f"art-{digest[:16]}"
        path = self.dir / f"{artifact_id}.{ext}"
        if not path.exists():
            tmp = path.with_name(f".{uuid.uuid4().hex}.tmp")
            tmp.write_bytes(data)
            os.replace(tmp, path)
        created = self.store.add_artifact(self.task_id, artifact_id, kind,
                                          path.relative_to(self.root).as_posix(), "sha256:" + digest,
                                          len(data), meta or {})
        return artifact_id, created

    def path(self, artifact_id: str) -> Path:
        row = self.store.artifact(self.task_id, artifact_id)
        if not row:
            raise KeyError(artifact_id)
        return self.root / row["path"]

    def text(self, artifact_id: str) -> str:
        return self.path(artifact_id).read_bytes().decode("utf-8", errors="replace")

    def read_lines(self, artifact_id: str, start_line: int, end_line: int, max_tokens: int = 2_000) -> dict:
        from .doc_tools import _numbered
        lines = self.text(artifact_id).splitlines()
        s = max(1, int(start_line))
        if s > len(lines):
            return {"artifact_id": artifact_id, "total_lines": len(lines), "text": "", "more": False}
        e = min(len(lines), max(s, int(end_line)), s + MAX_ARTIFACT_LINES_PER_READ - 1)
        text, e, cut = _numbered(lines, s, e, MAX_ARTIFACT_CHARS_PER_READ, max_tokens)
        return {"artifact_id": artifact_id, "total_lines": len(lines), "start_line": s, "end_line": e,
                "text": text, "more": e < len(lines), "cut_at_budget": cut}

    def grep(self, artifact_id: str, pattern: str, max_hits: int = 20, regex: bool = False) -> dict:
        rx = re.compile(pattern if regex else re.escape(pattern), re.I)
        hits, total = [], 0
        for i, line in enumerate(self.text(artifact_id).splitlines(), start=1):
            if rx.search(line):
                total += 1
                if len(hits) < max_hits:
                    hits.append({"line": i, "text": line[:240]})
        return {"artifact_id": artifact_id, "pattern": pattern, "total_hits": total, "hits": hits}
