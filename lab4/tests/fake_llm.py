"""Scripted chat models for deterministic harness tests (no network).

ScriptedAgentModel decides its next action from the durable store (usage.llm_calls is the
step number and survives restarts), so a resumed process continues the same script.
"""
from __future__ import annotations

import asyncio
import json
import time
import uuid
from pathlib import Path
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from harness.tokens import estimate_messages

HANDBOOK = "data/search/search_systems_handbook.md"


class _Base(BaseChatModel):
    delay_s: float = 0.0
    fail_with: Any = None

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools, **kw):
        return self

    def _result(self, msg: AIMessage, messages) -> ChatResult:
        n = estimate_messages(messages)
        msg.usage_metadata = {"input_tokens": int(n * 0.85), "output_tokens": 40, "total_tokens": int(n * 0.85) + 40}
        msg.response_metadata = {"finish_reason": "tool_calls" if msg.tool_calls else "stop"}
        return ChatResult(generations=[ChatGeneration(message=msg)])

    def _generate(self, messages, stop=None, run_manager=None, **kw):
        if self.fail_with:
            raise self.fail_with
        if self.delay_s:
            time.sleep(self.delay_s)
        return self._result(self.decide(messages), messages)

    async def _agenerate(self, messages, stop=None, run_manager=None, **kw):
        if self.fail_with:
            raise self.fail_with
        if self.delay_s:
            await asyncio.sleep(self.delay_s)
        return self._result(self.decide(messages), messages)

    def decide(self, messages) -> AIMessage:  # pragma: no cover
        raise NotImplementedError


def call(_tool, **args):
    return {"name": _tool, "args": args, "id": f"call_{uuid.uuid4().hex[:10]}", "type": "tool_call"}


class ScriptedAgentModel(_Base):
    """Steps (k = llm_calls so far, read from the task store):
       1 load_skill; 2..N-3 read_pages of the handbook (3 pages each, sequential);
       N-2 record_evidence (KEY FACT K1); N-1 write_section; N complete_task; then a final answer."""
    store_path: str = ""
    task_id: str = ""
    total_steps: int = 14
    parallel_reads: int = 1

    def step(self) -> int:
        from harness.store import TaskStore
        st = TaskStore(Path(self.store_path))
        try:
            return st.usage(self.task_id)["llm_calls"]
        finally:
            st.close()

    def decide(self, messages) -> AIMessage:
        k, n = self.step(), self.total_steps
        if k == 1:
            return AIMessage("", tool_calls=[call("load_skill", name="analyze_large_documents")])
        if 2 <= k <= n - 3:
            calls = []
            for j in range(self.parallel_reads):
                start = ((k - 2) * self.parallel_reads + j) * 3 + 1
                calls.append(call("read_pages", path=HANDBOOK, start_page=start, end_page=start + 2))
            return AIMessage("", tool_calls=calls)
        if k == n - 2:
            hb = (Path(self.store_path).parent.parent / HANDBOOK).read_text(encoding="utf-8").splitlines()
            line = next(i for i, l in enumerate(hb, 1) if "KEY FACT K1" in l)
            return AIMessage("", tool_calls=[call("record_evidence", claim="Kestrel runs 7 primary shards with 2 replicas",
                                                  source_path=HANDBOOK, start_line=line, end_line=line,
                                                  quote="runs 7 primary shards with 2 replicas each", kind="key_fact",
                                                  pinned=True)])
        if k == n - 1:
            return AIMessage("", tool_calls=[call("write_section", section_id="facts", title="Key facts",
                                                  markdown="K1: 7 primary shards x 2 replicas (E001).")])
        if k == n:
            return AIMessage("", tool_calls=[call("complete_task", final_note="done")])
        return AIMessage("Task complete. See reports/.")


SUMMARIZER_INPUTS: list[int] = []


class ScriptedSummarizer(_Base):
    def decide(self, messages) -> AIMessage:
        body = messages[-1].content
        SUMMARIZER_INPUTS.append(len(body))
        return AIMessage("DECISIONS: read handbook sequentially.\nFINDINGS: none new.\nOPEN QUESTIONS / NEXT STEPS: continue.")


def factory(store_path: Path, task_id: str, total_steps=14, parallel_reads=1, delay_s=0.0, fail_with=None):
    def make(settings, ctx):
        agent = ScriptedAgentModel(store_path=str(store_path), task_id=task_id, total_steps=total_steps,
                                   parallel_reads=parallel_reads, delay_s=delay_s, fail_with=fail_with)
        return agent, ScriptedSummarizer()
    return make


def dump(obj) -> str:
    return json.dumps(obj, default=str)
