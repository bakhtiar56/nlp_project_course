"""Lab 4 automation settings (environment / .env; nothing here is changeable by an agent)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from organizer.config import PROJECT_ROOT  # noqa: F401  (loads .env)


@dataclass(frozen=True)
class AutoConfig:
    root: Path                  # workspace (task root of every harness task)
    temporal_address: str
    namespace: str
    task_queue: str
    scan_interval_s: float      # detector poll period
    stable_scans: int           # consecutive scans with unchanged size+mtime before a file counts as complete
    schedule_id: str
    schedule_every: str         # e.g. "10m" (demo) - configurable period of the topic report
    traces_dir: Path

    @property
    def inbox(self) -> Path:
        return self.root / "inbox"

    @property
    def state_db(self) -> Path:
        return self.root / ".harness" / "automation.db"

    @property
    def faults_file(self) -> Path:
        return self.root / "automation" / "faults.json"


def load_auto_config() -> AutoConfig:
    e = os.environ.get
    root = Path(e("WORKSPACE_DIR") or PROJECT_ROOT / "workspace").resolve()
    return AutoConfig(
        root=root,
        temporal_address=e("TEMPORAL_ADDRESS", "localhost:7233"),
        namespace=e("TEMPORAL_NAMESPACE", "default"),
        task_queue=e("TEMPORAL_TASK_QUEUE", "lab4-agents"),
        scan_interval_s=float(e("DETECTOR_SCAN_INTERVAL_S", "5")),
        stable_scans=int(e("DETECTOR_STABLE_SCANS", "2")),
        schedule_id=e("TOPIC_SCHEDULE_ID", "topic-report"),
        schedule_every=e("TOPIC_SCHEDULE_EVERY", "10m"),
        traces_dir=Path(e("TRACES_DIR") or PROJECT_ROOT / "traces").resolve(),
    )


def parse_every(s: str) -> int:
    """'90s' / '10m' / '2h' -> seconds."""
    s = s.strip().lower()
    mult = {"s": 1, "m": 60, "h": 3600}.get(s[-1])
    return int(float(s[:-1]) * mult) if mult else int(s)
