"""Per-run harness context shared by middleware and tools, plus the stop exceptions."""
from __future__ import annotations

import time
from contextvars import ContextVar
from dataclasses import dataclass, field
from pathlib import Path

from organizer.catalog import Catalog
from organizer.workspace import Workspace

from .artifacts import ArtifactStore
from .limits import Limits
from .store import TaskStore
from .trace import RunTracer


# Token cap of the tool result currently being produced (set by ToolGuard per call; parallel
# calls each get their own copy). Read tools size their output to it instead of being offloaded.
CURRENT_RESULT_CAP: ContextVar[int | None] = ContextVar("current_result_cap", default=None)


class HarnessStop(Exception):
    """Raised by a guard to stop the run before an action. `status` is the task status to set
    (paused / cancelled / failed); a paused task can be resumed, possibly after raising limits."""

    def __init__(self, status: str, reason: str, detail: dict | None = None):
        super().__init__(reason)
        self.status = status
        self.reason = reason
        self.detail = detail or {}


@dataclass
class HarnessContext:
    task_id: str
    store: TaskStore
    workspace: Workspace
    catalog: Catalog
    artifacts: ArtifactStore
    tracer: RunTracer
    run_no: int
    model_name: str
    _run_started: float = field(default_factory=time.monotonic)
    _wall_base: float = 0.0
    stop_requested: HarnessStop | None = None   # set by tools (e.g. budget) -> next before_model stops

    @property
    def limits(self) -> Limits:
        # Re-read every time: the CLI may raise limits between runs; documents cannot.
        return self.store.limits(self.task_id)

    @property
    def root(self) -> Path:
        return self.workspace.root

    def elapsed_total(self) -> float:
        return self._wall_base + (time.monotonic() - self._run_started)

    def task(self) -> dict:
        return self.store.get_task(self.task_id)
