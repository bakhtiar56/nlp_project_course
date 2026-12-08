"""Embeddings with a durable cache.

* provider "nvidia": NVIDIA NIM /v1/embeddings, model EMBED_MODEL (pinned: nvidia/nemotron-3.5-embed-1b,
  2048 dims), input_type "passage" for indexed text and "query" for search queries, truncate=END.
* provider "hash": deterministic feature-hashing vectors (tests / offline only; not semantic).

Vectors are cached in <root>/.harness/embeddings.db keyed by sha256(model|input_type|text), so
re-indexing unchanged text costs no API calls and produces identical vectors.
"""
from __future__ import annotations

import array
import hashlib
import math
import re
import sqlite3
import threading
import time
from pathlib import Path

import httpx

from .config import NavConfig


class EmbedError(Exception):
    pass


class Embedder:
    def __init__(self, cfg: NavConfig, cache_path: Path):
        self.cfg = cfg
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.Lock()
        self.db = sqlite3.connect(str(cache_path), check_same_thread=False, timeout=30)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute("CREATE TABLE IF NOT EXISTS emb (k TEXT PRIMARY KEY, v BLOB)")
        self.usage = {"embed_calls": 0, "embed_tokens": 0, "cache_hits": 0}

    def _key(self, text: str, kind: str) -> str:
        return hashlib.sha256(f"{self.cfg.embed_model}|{self.cfg.embed_dims}|{kind}|{text}".encode()).hexdigest()

    def embed(self, texts: list[str], kind: str = "passage") -> list[list[float]]:
        out: list[list[float] | None] = [None] * len(texts)
        todo = []
        with self._lock:
            for i, t in enumerate(texts):
                r = self.db.execute("SELECT v FROM emb WHERE k=?", (self._key(t, kind),)).fetchone()
                if r:
                    out[i] = list(array.array("f", r[0]))
                    self.usage["cache_hits"] += 1
                else:
                    todo.append(i)
        for s in range(0, len(todo), self.cfg.embed_batch):
            idx = todo[s:s + self.cfg.embed_batch]
            vecs = self._call([texts[i] for i in idx], kind)
            with self._lock:
                for i, v in zip(idx, vecs):
                    out[i] = v
                    self.db.execute("INSERT OR REPLACE INTO emb(k, v) VALUES(?,?)",
                                    (self._key(texts[i], kind), array.array("f", v).tobytes()))
                self.db.commit()
        return out  # type: ignore[return-value]

    def _call(self, batch: list[str], kind: str) -> list[list[float]]:
        if self.cfg.embed_provider == "hash":
            self.usage["embed_calls"] += 1
            return [hash_vector(t, self.cfg.embed_dims) for t in batch]
        body = {"input": [t[:6000] for t in batch], "model": self.cfg.embed_model, "input_type": kind,
                "encoding_format": "float", "truncate": "END"}
        last = None
        for attempt in range(3):
            try:
                r = httpx.post(f"{self.cfg.embed_base_url}/embeddings", json=body, timeout=self.cfg.embed_timeout_s,
                               headers={"Authorization": f"Bearer {self.cfg.embed_api_key}"})
                if r.status_code in (429, 500, 502, 503, 504):
                    last = f"HTTP {r.status_code}"
                    time.sleep(1.5 * (2 ** attempt))
                    continue
                if r.status_code != 200:
                    raise EmbedError(f"embedding request failed: HTTP {r.status_code}: {r.text[:200]}")
                j = r.json()
                self.usage["embed_calls"] += 1
                self.usage["embed_tokens"] += (j.get("usage") or {}).get("total_tokens", 0)
                vecs = [d["embedding"] for d in sorted(j["data"], key=lambda d: d["index"])]
                if any(len(v) != self.cfg.embed_dims for v in vecs):
                    raise EmbedError(f"model returned {len(vecs[0])} dims, EMBED_DIMS={self.cfg.embed_dims}")
                return vecs
            except httpx.TransportError as exc:
                last = f"{type(exc).__name__}"
                time.sleep(1.5 * (2 ** attempt))
        raise EmbedError(f"embedding request failed after retries ({last})")

    def take_usage(self) -> dict:
        u, self.usage = self.usage, {"embed_calls": 0, "embed_tokens": 0, "cache_hits": 0}
        return u


_TOK = re.compile(r"[a-z0-9]+")


def hash_vector(text: str, dims: int) -> list[float]:
    """Deterministic bag of words + bigrams vector (offline tests only)."""
    v = [0.0] * dims
    toks = _TOK.findall(text.lower())
    for f in toks + [a + "_" + b for a, b in zip(toks, toks[1:])]:
        h = int(hashlib.md5(f.encode()).hexdigest(), 16)
        v[h % dims] += 1.0 if (h >> 64) & 1 else -1.0
    n = math.sqrt(sum(x * x for x in v)) or 1.0
    return [x / n for x in v]
