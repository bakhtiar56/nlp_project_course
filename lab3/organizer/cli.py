"""Interactive CLI for the file organizer.

History handling: the CLI owns `history` (a list of LangChain messages). Each turn sends
history + [HumanMessage] to the prebuilt graph and streams node updates; the new messages
emitted by the graph (AIMessages with tool_calls, ToolMessages with matching tool_call_id,
final AIMessage) are appended exactly once. The system prompt is not part of history.

Usage:
    python -m organizer.cli                        # interactive
    python -m organizer.cli --script demo/demo_script.txt
Commands: /exit or /quit, /history, /graph, /limit N, /catalog, /help
Script-only directives (simulate the human acting outside the agent):
    !copy <src> <dst>    copy a file (paths relative to the project root)
    !note <text>         write a note into the trace
"""
from __future__ import annotations

import argparse
import asyncio
import json
import shutil
import sys
import time
import uuid

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langgraph.errors import GraphRecursionError

from .agent import AgentBundle, build_agent
from .config import PROJECT_ROOT, load_settings
from .trace import Tracer, _short

HELP = """Commands: /exit | /quit  leave;  /history  message summary;  /graph  print the agent graph;
          /limit N  set max graph steps (recursion_limit);  /catalog  catalog summary;  /help"""


def check_history(history: list[BaseMessage]) -> list[str]:
    """Invariants: every tool call has exactly one ToolMessage, every ToolMessage answers a
    previous tool call, and no message object or message id appears twice."""
    problems, open_calls, answered, seen_ids, seen_objs = [], {}, set(), set(), set()
    for i, m in enumerate(history):
        if id(m) in seen_objs:
            problems.append(f"message #{i} appended twice")
        seen_objs.add(id(m))
        if getattr(m, "id", None):
            if m.id in seen_ids:
                problems.append(f"duplicate message id {m.id}")
            seen_ids.add(m.id)
        if isinstance(m, AIMessage):
            for tc in m.tool_calls:
                open_calls[tc["id"]] = tc["name"]
        elif isinstance(m, ToolMessage):
            if m.tool_call_id not in open_calls:
                problems.append(f"ToolMessage #{i} answers unknown tool_call_id {m.tool_call_id}")
            elif m.tool_call_id in answered:
                problems.append(f"tool_call_id {m.tool_call_id} answered twice")
            answered.add(m.tool_call_id)
    for cid, name in open_calls.items():
        if cid not in answered:
            problems.append(f"tool call {name} ({cid}) has no ToolMessage")
    return problems


def collapse(transitions: list[str]) -> str:
    """'tools -> tools -> tools' -> 'tools(x3)'. With parallel tool calls the prebuilt graph
    dispatches one tools task per call (Send), so each call yields its own 'tools' update."""
    out: list[str] = []
    for node in transitions:
        if out and out[-1].split("(x")[0] == node:
            base, _, n = out[-1].partition("(x")
            out[-1] = f"{base}(x{int(n.rstrip(')') or 1) + 1})"
        else:
            out.append(node)
    return " -> ".join(out)


def drop_unanswered_tail(new_msgs: list[BaseMessage]) -> list[BaseMessage]:
    """After an aborted turn, remove a trailing AIMessage whose tool calls never ran so the
    history stays a valid sequence for the next model call."""
    answered = {m.tool_call_id for m in new_msgs if isinstance(m, ToolMessage)}
    out = list(new_msgs)
    while out and isinstance(out[-1], AIMessage) and any(tc["id"] not in answered for tc in out[-1].tool_calls):
        out.pop()
    return out


class OrganizerCLI:
    def __init__(self, bundle: AgentBundle, tracer: Tracer, recursion_limit: int, quiet: bool = False):
        self.b = bundle
        self.tracer = tracer
        self.recursion_limit = recursion_limit
        self.history: list[BaseMessage] = []
        self.turn_no = 0
        self.quiet = quiet

    def say(self, text: str = "") -> None:
        print(text, flush=True)

    async def run_turn(self, user_text: str) -> str:
        self.turn_no += 1
        run_id = uuid.uuid4()
        human = HumanMessage(content=user_text, id=str(uuid.uuid4()))
        config = {"recursion_limit": self.recursion_limit, "run_id": run_id,
                  "run_name": f"turn-{self.turn_no}", "tags": ["lab1"]}
        t0 = time.time()
        self.tracer.event("turn_start", turn=self.turn_no, run_id=str(run_id), user=user_text,
                          history_len_before=len(self.history), recursion_limit=self.recursion_limit)
        self.tracer.md(f"\n## Turn {self.turn_no}\n\n`run_id: {run_id}`\n\n**User:** {user_text}\n")

        new_msgs: list[BaseMessage] = []
        transitions = ["__start__"]
        error = None
        try:
            async for chunk in self.b.agent.astream({"messages": self.history + [human]}, config,
                                                    stream_mode="updates"):
                for node, update in chunk.items():
                    transitions.append(node)
                    msgs = (update or {}).get("messages", []) if isinstance(update, dict) else []
                    self.tracer.event("node", turn=self.turn_no, run_id=str(run_id), node=node,
                                      step=len(transitions) - 1, n_messages=len(msgs))
                    for m in msgs:
                        new_msgs.append(m)
                        self._log_message(m, node, run_id)
            transitions.append("__end__")
        except GraphRecursionError:
            error = (f"Execution limit reached: the graph exceeded recursion_limit={self.recursion_limit} "
                     "steps and was stopped.")
        except Exception as exc:  # noqa: BLE001 - LLM/network failures must not kill the CLI
            error = f"{type(exc).__name__}: {exc}"

        if error:
            transitions.append("__interrupted__")
            new_msgs = drop_unanswered_tail(new_msgs)
            final = AIMessage(content=f"[Turn stopped] {error} Partial results above are kept.",
                              id=str(uuid.uuid4()))
            new_msgs.append(final)
            self.tracer.event("error", turn=self.turn_no, run_id=str(run_id), error=error)
            self.tracer.md(f"**Error:** {error}\n")
            answer = final.content
        else:
            last_ai = next((m for m in reversed(new_msgs) if isinstance(m, AIMessage)), None)
            answer = (last_ai.text if last_ai else "") or "(no answer)"

        # Append the user turn and every new graph message exactly once.
        self.history.extend([human] + new_msgs)
        problems = check_history(self.history)
        n_tool_calls = sum(len(m.tool_calls) for m in new_msgs if isinstance(m, AIMessage))
        self.tracer.event("turn_end", turn=self.turn_no, run_id=str(run_id), answer=answer,
                          transitions=transitions, transitions_compact=collapse(transitions), tool_calls=n_tool_calls, new_messages=len(new_msgs),
                          history_len_after=len(self.history), history_problems=problems,
                          seconds=round(time.time() - t0, 2))
        self.tracer.md(f"**Graph transitions:** `{collapse(transitions)}`\n")
        self.tracer.md(f"**Assistant:**\n\n{answer}\n")
        self.tracer.md(f"_history: {len(self.history)} messages, tool calls this turn: {n_tool_calls}, "
                       f"invariant problems: {problems or 'none'}_\n")
        if problems:
            self.say(f"[history check] {problems}")
        return answer

    def _log_message(self, m: BaseMessage, node: str, run_id) -> None:
        if isinstance(m, AIMessage):
            if m.text:
                self.tracer.event("ai_message", turn=self.turn_no, run_id=str(run_id), node=node,
                                  text=m.text, has_tool_calls=bool(m.tool_calls))
            for tc in m.tool_calls:
                args = json.dumps(tc["args"], ensure_ascii=False)
                self.tracer.event("tool_call", turn=self.turn_no, run_id=str(run_id), tool=tc["name"],
                                  tool_call_id=tc["id"], args=tc["args"])
                self.tracer.md(f"- `model` -> tool call **{tc['name']}** `{_short(args, 300)}` (id `{tc['id']}`)")
                if not self.quiet:
                    self.say(f"  -> {tc['name']}({_short(args, 160)})")
        elif isinstance(m, ToolMessage):
            content = m.content if isinstance(m.content, str) else json.dumps(m.content, default=str)
            is_error = m.status == "error" or '"ok": false' in content[:200]
            self.tracer.event("tool_result", turn=self.turn_no, run_id=str(run_id), tool=m.name,
                              tool_call_id=m.tool_call_id, is_error=is_error, content=_short(content, 4000))
            self.tracer.md_block(f"`tools` -> result of {m.name} ({'ERROR' if is_error else 'ok'}, "
                                 f"id {m.tool_call_id})", content, "json")
            if not self.quiet:
                self.say(f"     {'x' if is_error else '<-'} {m.name}: {_short(content, 140)}")

    def command(self, line: str) -> bool:
        """Handle a /command. Returns False when the CLI should exit."""
        cmd, *rest = line.split()
        if cmd in ("/exit", "/quit"):
            return False
        if cmd == "/help":
            self.say(HELP)
        elif cmd == "/history":
            kinds = {}
            for m in self.history:
                kinds[type(m).__name__] = kinds.get(type(m).__name__, 0) + 1
            self.say(f"{len(self.history)} messages {kinds}; invariant problems: {check_history(self.history) or 'none'}")
        elif cmd == "/graph":
            self.say(self.b.agent.get_graph().draw_mermaid())
        elif cmd == "/limit" and rest:
            self.recursion_limit = max(2, int(rest[0]))
            self.say(f"recursion_limit = {self.recursion_limit}")
            self.tracer.event("set_limit", recursion_limit=self.recursion_limit)
        elif cmd == "/catalog":
            for d in self.b.catalog.documents():
                self.say(f"  {d['current_path']:<50} {d['indexing_status']:<13} es_sync={d['es_sync']} {d['document_id'][:8]}")
        else:
            self.say(f"Unknown command. {HELP}")
        return True

    def directive(self, line: str) -> None:
        """Script directives simulate the human doing something outside the agent."""
        cmd, _, arg = line.partition(" ")
        if cmd == "!copy":
            src, dst = arg.split()
            dst_path = PROJECT_ROOT / dst
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PROJECT_ROOT / src, dst_path)
            self.say(f"[user action] copied {src} -> {dst}")
            self.tracer.event("user_action", action="copy", src=src, dst=dst)
            self.tracer.md(f"\n> **User action outside the agent:** copied `{src}` -> `{dst}`\n")
        elif cmd == "!note":
            self.tracer.event("note", text=arg)
            self.tracer.md(f"\n> _{arg}_\n")


async def main_async(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Lab 1 conversational file organizer")
    ap.add_argument("--script", help="run turns from a file (one per line) instead of stdin")
    ap.add_argument("--session-name", default=None, help="prefix for trace files")
    ap.add_argument("--no-mcp", action="store_true", help="start without the Elasticsearch MCP server")
    ap.add_argument("--limit", type=int, default=None, help="graph recursion_limit (execution limit)")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args(argv)

    settings = load_settings()
    bundle = await build_agent(settings, use_mcp=not args.no_mcp)
    tracer = Tracer(settings.traces_dir, args.session_name)
    cli = OrganizerCLI(bundle, tracer, args.limit or settings.recursion_limit, quiet=args.quiet)
    graph = bundle.agent.get_graph()
    tracer.event("session_start", model=settings.llm_model, base_url=settings.llm_base_url,
                 workspace=str(settings.workspace), es_index=settings.es_index,
                 tools=[t.name for t in bundle.tools], mcp_tools=bundle.mcp_tool_names,
                 mcp_error=bundle.mcp_error, skills_metadata=bundle.skills.metadata_block(),
                 recursion_limit=cli.recursion_limit, graph_nodes=list(graph.nodes),
                 graph_edges=[(e.source, e.target, e.conditional) for e in graph.edges],
                 system_prompt=bundle.system_prompt)
    tracer.md(f"# Session trace\n\nmodel `{settings.llm_model}`, ES index `{settings.es_index}`, "
              f"recursion_limit {cli.recursion_limit}\n\nMCP tools: {bundle.mcp_tool_names or 'UNAVAILABLE: ' + str(bundle.mcp_error)}\n\n"
              f"```mermaid\n{graph.draw_mermaid()}\n```\n")

    cli.say(f"File organizer ready (model {settings.llm_model}). MCP: "
            f"{', '.join(bundle.mcp_tool_names) if bundle.mcp_tool_names else 'UNAVAILABLE - ' + str(bundle.mcp_error)}")
    cli.say(HELP)

    lines = None
    if args.script:
        lines = [l.rstrip("\n") for l in open(args.script, encoding="utf-8")]
    try:
        while True:
            if lines is not None:
                if not lines:
                    break
                line = lines.pop(0).strip()
                if not line or line.startswith("#"):
                    continue
                cli.say(f"\nyou> {line}")
            else:
                try:
                    line = input("\nyou> ").strip()
                except (EOFError, KeyboardInterrupt):
                    break
                if not line:
                    continue
            if line.startswith("!"):
                cli.directive(line)
                continue
            if line.startswith("/"):
                if not cli.command(line):
                    break
                continue
            answer = await cli.run_turn(line)
            cli.say(f"\nassistant> {answer}")
    finally:
        tracer.event("session_end", turns=cli.turn_no, history_len=len(cli.history),
                     history_problems=check_history(cli.history))
        tracer.md(f"\n---\nSession closed after {cli.turn_no} turns; {len(cli.history)} messages in history.")
        tracer.close()
        await bundle.aclose()
        cli.say(f"Bye. Trace: {tracer.md_path}")
    return 0


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(asyncio.run(main_async()))


if __name__ == "__main__":
    main()
