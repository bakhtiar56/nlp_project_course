"""Build the prebuilt LangChain/LangGraph ReAct agent (create_agent) with file, catalog,
skill and Elasticsearch-MCP tools. No nodes, edges, reducers or loop are written by hand."""
from __future__ import annotations

import json
import os
import sys
from contextlib import AsyncExitStack
from dataclasses import dataclass, field

from langchain.agents import create_agent
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage
from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools
from langchain_openai import ChatOpenAI

from .catalog import Catalog
from .config import PROJECT_ROOT, Settings
from .prompt import build_system_prompt
from .skills import SkillRegistry
from .tools import build_catalog_tools, build_file_tools, build_skill_tool
from .workspace import Workspace


class ToolExceptionToObservation(AgentMiddleware):
    """Last line of defense: an exception escaping any tool (e.g. a dead MCP transport)
    becomes an error ToolMessage with the correct tool_call_id instead of crashing the turn."""

    @staticmethod
    def _as_message(request, exc: Exception) -> ToolMessage:
        call = request.tool_call
        body = {"ok": False, "tool": call["name"],
                "error": {"code": "TOOL_EXCEPTION", "message": f"{type(exc).__name__}: {exc}"}}
        return ToolMessage(content=json.dumps(body), tool_call_id=call["id"], name=call["name"], status="error")

    def wrap_tool_call(self, request, handler):
        try:
            return handler(request)
        except Exception as exc:  # noqa: BLE001
            return self._as_message(request, exc)

    async def awrap_tool_call(self, request, handler):
        try:
            return await handler(request)
        except Exception as exc:  # noqa: BLE001
            return self._as_message(request, exc)


class SkillGate(AgentMiddleware):
    """Selective skill loading made enforceable: a mutating tool only runs after its skill's
    full procedure has been loaded with load_skill. Otherwise the call returns an observation
    telling the model which skill to load (the model then loads it and retries)."""

    REQUIRED = {
        "move": "organize_files",
        "upsert_excerpts": "index_excerpts",
        "update_document_path": "index_excerpts",
    }

    def __init__(self, registry: SkillRegistry):
        super().__init__()
        self.registry = registry

    def _blocked(self, request) -> ToolMessage | None:
        call = request.tool_call
        skill = self.REQUIRED.get(call["name"])
        if skill and skill in self.registry.skills and skill not in self.registry.loaded:
            body = {"ok": False, "tool": call["name"], "error": {
                "code": "SKILL_NOT_LOADED",
                "message": f"Load the '{skill}' skill with load_skill before using {call['name']}; "
                           "nothing was changed."}}
            return ToolMessage(content=json.dumps(body), tool_call_id=call["id"], name=call["name"],
                               status="error")
        return None

    def wrap_tool_call(self, request, handler):
        return self._blocked(request) or handler(request)

    async def awrap_tool_call(self, request, handler):
        return self._blocked(request) or await handler(request)


@dataclass
class AgentBundle:
    agent: object
    system_prompt: str
    tools: list[BaseTool]
    mcp_tool_names: list[str]
    mcp_error: str | None
    skills: SkillRegistry
    workspace: Workspace
    catalog: Catalog
    stack: AsyncExitStack = field(default_factory=AsyncExitStack)

    async def aclose(self):
        await self.stack.aclose()


def make_llm(settings: Settings) -> ChatOpenAI:
    extra_body = None
    if settings.llm_enable_thinking is not None:
        # vLLM/NIM chat-template switch (e.g. Nemotron); ignored by providers that lack it.
        extra_body = {"chat_template_kwargs": {"enable_thinking": settings.llm_enable_thinking}}
    return ChatOpenAI(
        model=settings.llm_model,
        base_url=settings.llm_base_url,
        api_key=settings.llm_api_key,
        temperature=0,
        max_tokens=settings.llm_max_tokens,
        timeout=settings.llm_timeout_s,
        max_retries=2,
        extra_body=extra_body,
    )


def mcp_connection(settings: Settings) -> dict:
    """stdio connection to the separate Elasticsearch MCP server process."""
    command = os.environ.get("MCP_ES_COMMAND", sys.executable)
    args = os.environ.get("MCP_ES_ARGS", "-m mcp_es.server").split()
    env = dict(os.environ)
    env.update({"ES_URL": settings.es_url, "ES_INDEX": settings.es_index,
                "WORKSPACE_DIR": str(settings.workspace), "PYTHONIOENCODING": "utf-8"})
    return {"transport": "stdio", "command": command, "args": args, "cwd": str(PROJECT_ROOT), "env": env}


async def build_agent(settings: Settings, use_mcp: bool = True) -> AgentBundle:
    ws = Workspace(settings.workspace)
    ws.ensure_layout()
    catalog = Catalog(ws)
    skills = SkillRegistry(settings.skills_dir)
    stack = AsyncExitStack()

    mcp_tools: list[BaseTool] = []
    mcp_error = None
    if use_mcp:
        try:
            client = MultiServerMCPClient({"elasticsearch": mcp_connection(settings)})
            session = await stack.enter_async_context(client.session("elasticsearch"))
            mcp_tools = await load_mcp_tools(session, server_name="elasticsearch")
        except Exception as exc:  # noqa: BLE001 - MCP unavailable is a handled condition
            mcp_error = f"{type(exc).__name__}: {exc}"
    else:
        mcp_error = "MCP disabled by --no-mcp"

    if mcp_tools:
        mcp_status = (f"Connected. MCP tools: {', '.join(t.name for t in mcp_tools)}. "
                      f"Index: {settings.es_index}.")
    else:
        mcp_status = (f"UNAVAILABLE ({mcp_error}). File organization still works, but you cannot "
                      "index or search excerpts: tell the user and record nothing as indexed.")

    tools = (build_file_tools(ws, catalog) + build_catalog_tools(ws, catalog)
             + [build_skill_tool(skills)] + mcp_tools)
    system_prompt = build_system_prompt(skills.metadata_block(), mcp_status)
    agent = create_agent(
        model=make_llm(settings),
        tools=tools,
        system_prompt=system_prompt,
        middleware=[ToolExceptionToObservation(), SkillGate(skills)],
        name="file_organizer",
    )
    return AgentBundle(agent=agent, system_prompt=system_prompt, tools=tools,
                       mcp_tool_names=[t.name for t in mcp_tools], mcp_error=mcp_error,
                       skills=skills, workspace=ws, catalog=catalog, stack=stack)
