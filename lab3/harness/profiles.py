"""Agent profiles: what differs between task kinds that share one harness (Lab 3).

The runner, middleware (compaction, window/budget guards, tool-output bounds), checkpointer and
task store are identical for every kind; a profile only supplies tools, the system prompt, the
kickoff/resume text, completion criteria and what happens at the end of a turn or on a stop.
Lab 2 kinds (local, web) use DEFAULT; Lab 3 registers ingest, main, deep and exhaustive
(navsearch/profiles.py).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


@dataclass
class Profile:
    name: str
    build_tools: Callable | None = None          # (ctx, settings, skills, mcp_tools) -> list
    build_prompt: Callable | None = None         # (ctx, skills, mcp_status) -> str
    kickoff: Callable | None = None              # (task, ctx) -> str
    resume: Callable | None = None               # (task, ctx, run_no) -> str
    missing: Callable | None = None              # (ctx) -> list[str]
    on_stop: Callable | None = None              # (ctx, HarnessStop) -> None
    on_turn_start: Callable | None = None        # (ctx, user_message) -> user_message
    on_turn_end: Callable | None = None          # (ctx, messages) -> None
    source_dirs: Callable | None = None          # (task) -> tuple[str, ...]
    middleware: Callable | None = None           # (ctx) -> list[AgentMiddleware]
    conversational: bool = False                 # end of a turn -> status idle (no nudges)
    use_mcp: bool = True
    required_skills: dict = field(default_factory=dict)   # tool name -> skill that must be loaded


PROFILES: dict[str, Profile] = {}


def register(p: Profile) -> Profile:
    PROFILES[p.name] = p
    return p


def get_profile(kind: str) -> Profile | None:
    return PROFILES.get(kind)
