"""Configuration from environment variables (.env is loaded but never committed)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    llm_base_url: str
    llm_api_key: str
    llm_model: str
    llm_timeout_s: float
    llm_max_tokens: int
    llm_enable_thinking: bool | None
    workspace: Path
    skills_dir: Path
    traces_dir: Path
    es_url: str
    es_index: str
    recursion_limit: int
    mcp_startup_timeout_s: float


def load_settings() -> Settings:
    def env(name: str, default: str | None = None) -> str:
        value = os.environ.get(name, default)
        if value is None:
            raise RuntimeError(f"Missing required environment variable {name} (see .env.example)")
        return value

    return Settings(
        llm_base_url=env("LLM_BASE_URL"),
        llm_api_key=env("LLM_API_KEY"),
        llm_model=env("LLM_MODEL", "nvidia/nemotron-3.5-super-vl-120b-a12b"),
        llm_timeout_s=float(env("LLM_TIMEOUT_S", "120")),
        llm_max_tokens=int(env("LLM_MAX_TOKENS", "8192")),
        llm_enable_thinking={"true": True, "false": False}.get(env("LLM_ENABLE_THINKING", "").lower()),
        workspace=Path(env("WORKSPACE_DIR", str(PROJECT_ROOT / "workspace"))).resolve(),
        skills_dir=Path(env("SKILLS_DIR", str(PROJECT_ROOT / "skills"))).resolve(),
        traces_dir=Path(env("TRACES_DIR", str(PROJECT_ROOT / "traces"))).resolve(),
        es_url=env("ES_URL", "http://localhost:9200"),
        es_index=env("ES_INDEX", "lab1-excerpts"),
        recursion_limit=int(env("AGENT_RECURSION_LIMIT", "60")),
        mcp_startup_timeout_s=float(env("MCP_STARTUP_TIMEOUT_S", "30")),
    )
