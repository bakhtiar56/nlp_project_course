"""Build the harnessed agent: the same prebuilt create_agent ReAct loop as Lab 1, extended only
through middleware hooks, wrapped tools and a durable checkpointer (no hand-written graph)."""
from __future__ import annotations

from contextlib import AsyncExitStack
from dataclasses import dataclass, field
from pathlib import Path

from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI

from organizer.agent import SkillGate, ToolExceptionToObservation, mcp_connection
from organizer.config import Settings
from organizer.skills import SkillRegistry
from organizer.tools import build_catalog_tools, build_file_tools, build_skill_tool

from .compaction import CompactionMiddleware
from .context import HarnessContext
from .doc_tools import build_doc_tools
from .guards import ModelGuard, RunGuard, ToolGuard
from .prompt import build_prompt
from .research_tools import build_research_tools
from .task_tools import build_task_tools
from .tokens import estimate_text, estimate_tools

PROJECT_ROOT = Path(__file__).resolve().parent.parent


# Tests replace this with a scripted model factory (tests/fake_llm.py); None = real models.
MODEL_FACTORY = None


class HarnessSkillGate(SkillGate):
    REQUIRED = {**SkillGate.REQUIRED, "web_search": "web_research", "doc_outline": "analyze_large_documents"}


@dataclass
class HarnessBundle:
    agent: object
    tools: list
    system_prompt: str
    fixed_tokens: int
    mcp_error: str | None
    stack: AsyncExitStack = field(default_factory=AsyncExitStack)


def make_models(settings: Settings, ctx: HarnessContext):
    lim = ctx.limits
    extra = None
    if settings.llm_enable_thinking is not None:
        extra = {"chat_template_kwargs": {"enable_thinking": settings.llm_enable_thinking}}
    common = dict(model=settings.llm_model, base_url=settings.llm_base_url, api_key=settings.llm_api_key,
                  temperature=0, max_retries=0, timeout=lim.llm_timeout_s)  # retries: ModelGuard (accounted)
    agent_llm = ChatOpenAI(max_tokens=lim.output_reservation, extra_body=extra, **common)
    summarizer = ChatOpenAI(max_tokens=lim.summary_max_tokens,
                            extra_body={"chat_template_kwargs": {"enable_thinking": False}}, **common)
    return agent_llm, summarizer


async def build_harness_agent(ctx: HarnessContext, settings: Settings, checkpointer, use_mcp: bool = True,
                              fixtures_dir: Path | None = None) -> HarnessBundle:
    task = ctx.task()
    web = task["kind"] == "web"
    skills = SkillRegistry(settings.skills_dir)
    skills.loaded.update(task["loaded_skills"])            # gate state survives restarts
    stack = AsyncExitStack()
    mcp_tools, mcp_error = [], None
    if use_mcp:
        try:
            client = MultiServerMCPClient({"elasticsearch": mcp_connection(settings)})
            session = await stack.enter_async_context(client.session("elasticsearch"))
            mcp_tools = await load_mcp_tools(session, server_name="elasticsearch")
        except Exception as exc:  # noqa: BLE001
            mcp_error = f"{type(exc).__name__}: {exc}"
    else:
        mcp_error = "disabled (--no-mcp)"
    mcp_status = ("connected: " + ", ".join(t.name for t in mcp_tools)) if mcp_tools else \
        f"UNAVAILABLE ({mcp_error}); do not claim anything was indexed."

    file_tools = [t for t in build_file_tools(ctx.workspace, ctx.catalog) if t.name != "web_fetch"]
    tools = (file_tools + build_catalog_tools(ctx.workspace, ctx.catalog)
             + [build_skill_tool(skills, on_load=lambda n: ctx.store.add_loaded_skill(ctx.task_id, n))]
             + build_doc_tools(ctx) + build_task_tools(ctx)
             + (build_research_tools(ctx, fixtures_dir or PROJECT_ROOT / "fixtures") if web else [])
             + mcp_tools)
    system_prompt = build_prompt(skills.metadata_block(), mcp_status, web)
    fixed = estimate_text(system_prompt) + estimate_tools(tools)
    agent_llm, summarizer = (MODEL_FACTORY or make_models)(settings, ctx)
    agent = create_agent(
        model=agent_llm,
        tools=tools,
        system_prompt=system_prompt,
        middleware=[RunGuard(ctx), CompactionMiddleware(ctx, summarizer, fixed), ModelGuard(ctx),
                    ToolGuard(ctx), ToolExceptionToObservation(), HarnessSkillGate(skills)],
        checkpointer=checkpointer,
        name="research_harness",
    )
    return HarnessBundle(agent=agent, tools=tools, system_prompt=system_prompt, fixed_tokens=fixed,
                         mcp_error=mcp_error, stack=stack)
