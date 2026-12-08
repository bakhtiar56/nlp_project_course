"""Task limits: user configuration only (JSON file + CLI --set overrides).

Nothing read from documents or web pages can change these values: the agent has no tool that
writes limits, and the harness reads them from the task row that only the CLI updates.
"""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path

# Measured, not assumed: the NVIDIA endpoint answers an oversized request with
# {"type": "context_length", "limit": 1000000, ...} for nvidia/nemotron-3.5-super-vl-120b-a12b
# (probe recorded in README "Model and context window").
ACTUAL_CONTEXT_WINDOWS = {
    "nvidia/nemotron-3.5-super-vl-120b-a12b": 1_000_000,
}


@dataclass
class Limits:
    # model window
    model_context_window: int = 1_000_000   # actual provider limit (tokens)
    working_context_limit: int = 40_000     # reproducible working limit (<= actual)
    output_reservation: int = 4_096         # max_tokens requested per agent call
    estimation_margin: float = 0.10         # added to every token estimate
    compaction_trigger_ratio: float = 0.70  # compact when input > ratio * admissible input
    compaction_target_ratio: float = 0.45   # after compaction input should be <= this
    keep_recent_messages: int = 8           # tail kept verbatim (pairs never split)
    summary_max_tokens: int = 1_500         # output cap of one summarization call
    compaction_chunk_tokens: int = 9_000    # input cap of one summarization call
    max_compaction_rounds: int = 3          # per model call (no endless compaction)
    # total task budget (cumulative across restarts)
    max_total_tokens: int = 1_500_000       # input + output, incl. failed + compaction calls
    max_model_calls: int = 150              # agent steps (each model call = 1 step)
    max_tool_calls: int = 400
    max_wall_seconds: float = 5_400.0       # task deadline: cumulative active time
    # web
    max_search_calls: int = 15              # search-provider calls (cache hits are free)
    max_http_requests: int = 60             # every HTTP request: retries and redirect hops too
    max_download_bytes: int = 12_000_000
    max_page_bytes: int = 1_500_000         # per response; larger bodies are cut and marked
    max_redirects: int = 5
    max_links_per_page: int = 8
    # tool output
    max_tool_result_tokens: int = 2_500     # one tool result fed to the model
    max_step_tool_tokens: int = 6_000       # all tool results of one model step together
    # time / retries
    llm_timeout_s: float = 180.0
    http_timeout_s: float = 15.0
    tool_timeout_s: float = 90.0
    max_retries: int = 2                    # per LLM call and per HTTP request
    backoff_base_s: float = 1.0
    # completion criteria
    min_evidence: int = 8
    min_sources_read: int = 0               # web tasks set >= 5
    max_harness_nudges: int = 3             # "continue" messages when the model stops early
    # progress monitor (repeated actions without new evidence)
    reads_without_progress_notice: int = 10 # notice appended to the tool result
    reads_without_progress_block: int = 16  # read tools refused until evidence/section is written
    reads_without_progress_stop: int = 40   # stop the run: no progress
    evidence_per_section_gate: int = 15     # new evidence since the last write_section before reads/records are refused

    def validate(self) -> None:
        if self.working_context_limit > self.model_context_window:
            raise ValueError(f"working_context_limit {self.working_context_limit} exceeds the actual "
                             f"model window {self.model_context_window}")
        if self.output_reservation >= self.working_context_limit // 2:
            raise ValueError("output_reservation must be well below the working context limit")
        if not (0 < self.compaction_target_ratio < self.compaction_trigger_ratio <= 1):
            raise ValueError("need 0 < compaction_target_ratio < compaction_trigger_ratio <= 1")
        for f in fields(self):
            v = getattr(self, f.name)
            if isinstance(v, (int, float)) and v < 0:
                raise ValueError(f"{f.name} must be >= 0")

    @property
    def admissible_input(self) -> int:
        """Largest estimated input (with margin applied) that may be sent in one call."""
        return self.working_context_limit - self.output_reservation

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict) -> "Limits":
        known = {f.name for f in fields(cls)}
        unknown = set(d) - known
        if unknown:
            raise ValueError(f"unknown limit(s): {', '.join(sorted(unknown))}")
        lim = cls(**d)
        lim.validate()
        return lim

    def with_overrides(self, pairs: list[str]) -> "Limits":
        d = self.to_dict()
        types = {f.name: f.type for f in fields(self)}
        for pair in pairs or []:
            if "=" not in pair:
                raise ValueError(f"expected key=value, got {pair!r}")
            k, v = pair.split("=", 1)
            k = k.strip()
            if k not in d:
                raise ValueError(f"unknown limit {k!r}")
            t = types[k]
            d[k] = float(v) if t in ("float", float) else int(float(v))
        return Limits.from_dict(d)


def load_limits(path: str | Path | None, overrides: list[str] | None = None,
                model: str | None = None) -> Limits:
    base = Limits()
    if model in ACTUAL_CONTEXT_WINDOWS:
        base.model_context_window = ACTUAL_CONTEXT_WINDOWS[model]
    d = base.to_dict()
    if path:
        d.update(json.loads(Path(path).read_text(encoding="utf-8")))
    return Limits.from_dict(d).with_overrides(overrides or [])
