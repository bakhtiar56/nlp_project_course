"""Workspace containment: every file tool resolves paths through here."""
from __future__ import annotations

import hashlib
from pathlib import Path, PurePosixPath


class ToolError(Exception):
    """An expected failure that becomes an observation for the agent."""

    def __init__(self, code: str, message: str, **details):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details


class Workspace:
    PROTECTED_DIRS = (".harness",)   # Lab 2: durable state db, checkpoints and artifacts

    def __init__(self, root: Path, source_dirs: tuple[str, ...] | list[str] = ()):
        self.root = Path(root).resolve()
        # Lab 3: extra folders inside the workspace that act like input/ (new-file ingestion batches)
        self.source_dirs = tuple((self.root / d).resolve() for d in source_dirs)
        self.input_dir = self.root / "input"
        self.data_dir = self.root / "data"
        self.catalog_path = self.root / "catalog.json"

    def ensure_layout(self) -> None:
        self.input_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def resolve(self, path: str) -> Path:
        """Normalize a workspace-relative path; reject escapes (``..``, absolute, symlinks)."""
        if path is None or not str(path).strip():
            raise ToolError("INVALID_PATH", "Path must be a non-empty workspace-relative path.")
        raw = str(path).strip().replace("\\", "/")
        # Accept an optional leading "workspace/" because users and models often say it.
        if raw == "workspace" or raw == "workspace/":
            raw = "."
        elif raw.startswith("workspace/"):
            raw = raw[len("workspace/"):]
        p = Path(raw)
        if p.is_absolute() or PurePosixPath(raw).is_absolute() or (len(raw) > 1 and raw[1] == ":"):
            candidate = p
        else:
            candidate = self.root / raw
        # resolve() follows symlinks, so a link pointing outside is caught too.
        resolved = candidate.resolve()
        if resolved != self.root and not resolved.is_relative_to(self.root):
            raise ToolError(
                "OUTSIDE_WORKSPACE",
                f"Path '{path}' resolves outside the workspace; only paths inside workspace/ are allowed.",
            )
        if resolved != self.root and resolved.relative_to(self.root).parts[0] in self.PROTECTED_DIRS:
            raise ToolError("PROTECTED_PATH", f"'{path}' is harness state (.harness/); it is not accessible to "
                            "file tools. Use read_artifact for saved artifacts.")
        return resolved

    def rel(self, path: Path) -> str:
        """Workspace-relative POSIX path, e.g. 'data/courses/a.md'."""
        r = Path(path).resolve().relative_to(self.root).as_posix()
        return r if r else "."

    def area(self, path: Path) -> str:
        """Top-level area of a resolved path: 'input', 'data' or 'other'."""
        rel = self.rel(path)
        top = rel.split("/", 1)[0]
        rp = Path(path).resolve()
        if any(rp == d or rp.is_relative_to(d) for d in self.source_dirs):
            return "input"
        return top if top in ("input", "data") else "other"

    def is_source_root(self, path: Path) -> bool:
        return Path(path).resolve() in (self.input_dir.resolve(), *self.source_dirs)


def sha256_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    return sha256_bytes(Path(path).read_bytes())


def read_text_utf8(path: Path) -> str:
    try:
        return Path(path).read_bytes().decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ToolError("NOT_UTF8", f"File is not valid UTF-8 text: {exc}") from exc
