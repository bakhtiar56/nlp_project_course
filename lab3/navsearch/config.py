"""Lab 3 configuration: Elasticsearch level indices, embedding model and fragmenting rules.

All values come from the environment (.env); nothing here is changeable by the agent.
"""
from __future__ import annotations

import os
from dataclasses import dataclass

from organizer.config import PROJECT_ROOT  # noqa: F401  (loads .env)

# Fragmenting (deterministic code, applied inside every agent-chosen section)
MAX_FRAGMENT_LINES = 24
MAX_FRAGMENT_CHARS = 2_400
# L1 validation
MAX_SECTIONS = 80
SUMMARY_MIN_CHARS, SUMMARY_MAX_CHARS = 40, 1_500


@dataclass(frozen=True)
class NavConfig:
    es_url: str
    index_prefix: str
    embed_provider: str     # nvidia | hash (offline/tests)
    embed_base_url: str
    embed_model: str
    embed_dims: int
    embed_api_key: str
    embed_batch: int = 16
    embed_timeout_s: float = 60.0

    @property
    def l0(self) -> str:
        return f"{self.index_prefix}-l0"

    @property
    def l1(self) -> str:
        return f"{self.index_prefix}-l1"

    @property
    def l2(self) -> str:
        return f"{self.index_prefix}-l2"

    def public(self) -> dict:
        return {"es_url": self.es_url, "indices": [self.l0, self.l1, self.l2], "embed_provider": self.embed_provider,
                "embed_model": self.embed_model, "embed_dims": self.embed_dims}


def load_nav_config() -> NavConfig:
    e = os.environ.get
    return NavConfig(
        es_url=e("ES_URL", "http://localhost:9200"),
        index_prefix=e("LEVELS_INDEX_PREFIX", "lab3"),
        embed_provider=e("EMBED_PROVIDER", "nvidia"),
        embed_base_url=e("EMBED_BASE_URL", "https://integrate.api.nvidia.com/v1"),
        embed_model=e("EMBED_MODEL", "nvidia/nemotron-3.5-embed-1b"),
        embed_dims=int(e("EMBED_DIMS", "2048")),
        embed_api_key=e("EMBED_API_KEY") or e("LLM_API_KEY", ""),
    )
