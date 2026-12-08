"""Token estimation for the context-window guard.

The provider exposes no tokenizer endpoint, so the harness uses a character-class estimate fitted
against the provider's reported ``usage.prompt_tokens`` (scripts/calibrate_tokens.py, numbers in
README and traces/token_calibration.json):

    tokens ~= words + (letters beyond 4 per word) / 6 + digits + punctuation/symbols

Measured estimate/actual ratio: prose 1.09, JSON tool result 1.10, web text 1.12, id/number-dense
JSON 1.16 -> conservative for every content type (a flat chars/3 rule under-estimated dense JSON
by 45 %). Every check adds Limits.estimation_margin on top, and each model call logs
estimate vs. reported usage so the calibration stays verifiable in the traces.
"""
from __future__ import annotations

import json
import math
import re
from typing import Iterable

from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.utils.function_calling import convert_to_openai_tool

CHARS_PER_TOKEN = 3.0      # only used for rough preview sizing; checks use estimate_text
MESSAGE_OVERHEAD = 6
_WORD = re.compile(r"[A-Za-z]+")
_DIGIT = re.compile(r"\d")
_PUNCT = re.compile(r"[^\sA-Za-z\d]")


def estimate_text(text: str) -> int:
    if not text:
        return 0
    words = _WORD.findall(text)
    letters = sum(len(w) for w in words)
    return math.ceil(len(words) + max(0, letters - 4 * len(words)) / 6
                     + len(_DIGIT.findall(text)) + len(_PUNCT.findall(text)))


def truncate_to_tokens(text: str, max_tokens: int) -> str:
    """Longest prefix of text whose estimate is <= max_tokens (binary search)."""
    if estimate_text(text) <= max_tokens:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if estimate_text(text[:mid]) <= max_tokens:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo]


def _content_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for p in content:
            if isinstance(p, str):
                parts.append(p)
            elif isinstance(p, dict):
                parts.append(str(p.get("text") or p.get("content") or json.dumps(p)))
        return "\n".join(parts)
    return str(content)


def estimate_message(m: BaseMessage) -> int:
    n = MESSAGE_OVERHEAD + estimate_text(_content_text(m.content))
    if isinstance(m, AIMessage) and m.tool_calls:
        for tc in m.tool_calls:
            n += estimate_text(tc["name"]) + estimate_text(json.dumps(tc.get("args", {}), ensure_ascii=False)) + 8
    return n


def estimate_messages(messages: Iterable[BaseMessage]) -> int:
    return sum(estimate_message(m) for m in messages)


def estimate_tools(tools) -> int:
    total = 0
    for t in tools:
        schema = t if isinstance(t, dict) else convert_to_openai_tool(t)
        total += estimate_text(json.dumps(schema, ensure_ascii=False)) + 4
    return total


def with_margin(n: int, margin: float) -> int:
    return math.ceil(n * (1.0 + margin))
