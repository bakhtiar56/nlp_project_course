"""Task runner: one process run of a task (start or resume), with durable checkpoints.

Run lifecycle
  queued/paused/failed --run--> running --(complete_task)--> completed
                                       --(HarnessStop: budget/deadline/pause/context)--> paused
                                       --(cancel)--> cancelled        --(error)--> failed
On every stop the harness writes reports/<task>/partial_report.md from the durable store.

Crash windows (documented in README):
  * a tool finished but the step's checkpoint was not written -> on resume the AIMessage has tool
    calls without results; the runner appends "interrupted" ToolMessages so history stays valid
    and the agent re-checks state (all write tools are idempotent, so a repeat is harmless);
  * a URL left in status "running" -> reset to "selected" (fetch again; content-addressed
    artifacts and unchanged data/web files are not duplicated).
"""
from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from langgraph.errors import GraphRecursionError

from organizer.catalog import Catalog
from organizer.config import Settings
from organizer.workspace import Workspace

from .agent import build_harness_agent
from .artifacts import ArtifactStore
from .context import HarnessContext, HarnessStop
from .guards import budget_snapshot
from .profiles import get_profile
from .report import write_report
from .store import TaskStore
from .trace import RunTracer, preview


def state_dir(root: Path) -> Path:
    return Path(root) / ".harness"


def open_store(root: Path) -> TaskStore:
    return TaskStore(state_dir(root) / "state.db")


def kickoff_message(task: dict, ctx: HarnessContext) -> str:
    lim = ctx.limits
    lines = [f"[TASK {task['task_id']}] kind={task['kind']}", f"Goal: {task['goal']}", "Constraints:"]
    lines += [f"  {i}. {c}" for i, c in enumerate(task["constraints"], 1)]
    if task["documents"]:
        lines.append("Documents / scope: " + ", ".join(task["documents"]))
    lines.append(f"Completion criteria: >= {lim.min_evidence} evidence records, an overview written with "
                 f"write_section" + (f", >= {lim.min_sources_read} fetched sources" if lim.min_sources_read else "")
                 + "; then call complete_task.")
    lines.append("Budget (enforced by the harness): " + json.dumps(budget_snapshot(ctx)))
    lines.append("Start by loading the relevant skill. Work autonomously until complete_task succeeds.")
    return "\n".join(lines)


def resume_message(task: dict, ctx: HarnessContext, run_no: int) -> str:
    st = ctx.store
    prog = task["progress"] or {}
    return (f"[harness] Process restarted (run {run_no}). State restored from the durable checkpoint and task "
            f"store: status was '{task['status']}' ({task['stop_reason'] or 'no reason'}). Saved progress: "
            f"{len(st.evidence(task['task_id']))} evidence records, sections "
            f"{[s['section_id'] for s in st.sections(task['task_id'])]}, queue {st.queue_counts(task['task_id'])}, "
            f"plan {json.dumps(task['plan'])[:600]}, notes: {str(prog.get('notes', ''))[:400]}. "
            f"Budget: {json.dumps(budget_snapshot(ctx))}. Remaining completion criteria: "
            f"{'; '.join(missing_criteria(ctx)) or 'none - check quality, then complete_task'}. "
            "Continue from saved progress; do not redo completed work (list_evidence shows what is recorded).")


def nudge_message(missing: list[str]) -> str:
    return ("[harness] The task is not complete" + (f" (missing: {'; '.join(missing)})" if missing else "")
            + ". Continue autonomously; call complete_task when the criteria are met. If you cannot make "
              "progress, write what you have with write_section and update_progress, then call complete_task.")


def dangling_repairs(messages: list) -> list[ToolMessage]:
    """ToolMessages for tool calls that never got a result (crash between tool and checkpoint)."""
    answered = {m.tool_call_id for m in messages if isinstance(m, ToolMessage)}
    for m in reversed(messages):
        if isinstance(m, AIMessage):
            return [ToolMessage(content=json.dumps({"ok": False, "tool": tc["name"], "error": {
                "code": "INTERRUPTED", "message": "The process stopped before this call's result was checkpointed. "
                "Its effect is unknown: check state (tools are idempotent) and repeat if needed."}}),
                tool_call_id=tc["id"], name=tc["name"], status="error")
                for tc in (m.tool_calls or []) if tc["id"] not in answered]
    return []


def missing_criteria(ctx: HarnessContext) -> list[str]:
    lim, st, tid = ctx.limits, ctx.store, ctx.task_id
    out = []
    if len(st.evidence(tid)) < lim.min_evidence:
        out.append(f"evidence {len(st.evidence(tid))}/{lim.min_evidence}")
    if not st.sections(tid):
        out.append("no overview section")
    if st.queue_counts(tid).get("done", 0) < lim.min_sources_read:
        out.append(f"sources read {st.queue_counts(tid).get('done', 0)}/{lim.min_sources_read}")
    return out


async def run_task(*, root: Path, task_id: str, settings: Settings, traces_dir: Path, user_message: str | None = None,
                   use_mcp: bool = True, auto_continue: bool = True, quiet: bool = False,
                   fixtures_dir: Path | None = None) -> dict:
    store = open_store(root)
    task = store.get_task(task_id)
    if task is None:
        raise SystemExit(f"unknown task {task_id}")
    if task["status"] == "cancelled":
        raise SystemExit(f"task {task_id} is cancelled; cancelled tasks are not resumed")
    if task["status"] == "completed" and not user_message:
        print(f"task {task_id} already completed")
        return {"status": "completed"}
    profile = get_profile(task["kind"])
    if task["status"] == "completed" and profile and profile.conversational:
        store.set_status(task_id, "idle", None)
        task = store.get_task(task_id)
    run_no = store.bump_runs(task_id)
    ws = Workspace(root, profile.source_dirs(task) if profile and profile.source_dirs else ())
    ws.ensure_layout()
    tracer = RunTracer(traces_dir, task_id, run_no)
    ctx = HarnessContext(task_id=task_id, store=store, workspace=ws, catalog=Catalog(ws),
                         artifacts=ArtifactStore(ws.root, store, task_id), tracer=tracer, run_no=run_no,
                         model_name=settings.llm_model)
    ctx._wall_base = store.usage(task_id)["wall_seconds"]
    prev_status = task["status"]
    lim0 = store.limits(task_id)
    rsp = store.usage(task_id).get("reads_since_progress", 0)
    if rsp > lim0.reads_without_progress_block:
        # Explicit resume after a no-progress stop: keep reads blocked until evidence is recorded,
        # but do not stop again on the very first call.
        store.add_usage(task_id, reads_since_progress=lim0.reads_without_progress_block - rsp)
    store.set_control(task_id, None)
    store.set_status(task_id, "running", None)
    fixed_urls = store.q("SELECT url_id FROM urls WHERE task_id=? AND status='running'", task_id)
    for r in fixed_urls:
        store.update_url(task_id, r["url_id"], status="selected", reason="interrupted fetch (crash window): refetch")
    lim = ctx.limits
    tracer.log("run_start", task_id=task_id, run=run_no, previous_status=prev_status, model=settings.llm_model,
               thinking=settings.llm_enable_thinking, limits=lim.to_dict(), usage_before=store.usage(task_id),
               reset_running_urls=[r["url_id"] for r in fixed_urls])
    t_start = time.monotonic()
    stop: HarnessStop | None = None
    final_messages: list = []
    result_status = None
    say = (lambda *_: None) if quiet else print

    async with AsyncSqliteSaver.from_conn_string(str(state_dir(root) / "checkpoints.db")) as saver:
        bundle = await build_harness_agent(ctx, settings, saver, use_mcp=use_mcp, fixtures_dir=fixtures_dir)
        tracer.log("agent_built", tools=[t.name for t in bundle.tools], fixed_prompt_tokens=bundle.fixed_tokens,
                   mcp_error=bundle.mcp_error, admissible_input=lim.admissible_input)
        config = {"configurable": {"thread_id": task["thread_id"]},
                  # Safety net only: each step is ~4 graph nodes (2 guard hooks, model, tools);
                  # the real step limit is ModelGuard's max_model_calls budget.
                  "recursion_limit": 6 * lim.max_model_calls + 100,
                  "run_name": f"{task_id}-run{run_no}"}
        snap = await bundle.agent.aget_state(config)
        prior = snap.values.get("messages", []) if snap and snap.values else []
        repairs = dangling_repairs(prior)
        if repairs:
            tracer.log("repair_dangling_tool_calls", ids=[r.tool_call_id for r in repairs])
        if user_message:
            if profile and profile.on_turn_start:
                user_message = profile.on_turn_start(ctx, user_message)
            first = HumanMessage(user_message)
        elif prior:
            first = HumanMessage((profile.resume if profile and profile.resume else resume_message)(task, ctx, run_no))
        else:
            first = HumanMessage((profile.kickoff if profile and profile.kickoff else kickoff_message)(task, ctx))
        tracer.log("restored", checkpoint_messages=len(prior), first_message=preview(first.content, 1500))
        say(f"[{task_id}] run {run_no}: {'resumed with ' + str(len(prior)) + ' checkpointed messages' if prior else 'started'}")
        pending = {"messages": [*repairs, first]}
        nudges = 0

        async def drive():
            nonlocal pending, nudges
            while True:
                async for update in bundle.agent.astream(pending, config, stream_mode="updates"):
                    for node, val in (update or {}).items():
                        msgs = (val or {}).get("messages", []) if isinstance(val, dict) else []
                        tracer.log("node", node=node, new_messages=len(msgs))
                        for m in msgs:
                            if isinstance(m, AIMessage) and m.content and not quiet and not m.tool_calls:
                                print(f"  agent: {preview(m.content, 300)}")
                            if isinstance(m, AIMessage) and m.tool_calls and not quiet:
                                print("  → " + ", ".join(tc["name"] for tc in m.tool_calls))
                if store.get_task(task_id)["status"] == "completed":
                    return
                if ctx.stop_requested:
                    raise ctx.stop_requested
                if profile and profile.conversational:
                    return                         # end of a user turn: the agent answered
                miss = (profile.missing if profile and profile.missing else missing_criteria)(ctx)
                if not auto_continue or nudges >= lim.max_harness_nudges:
                    raise HarnessStop("paused", "agent ended its turn without completing the task"
                                      + (f" (missing: {'; '.join(miss)})" if miss else ""))
                nudges += 1
                tracer.log("harness_nudge", n=nudges, missing=miss)
                pending = {"messages": [HumanMessage(nudge_message(miss))]}

        main = asyncio.create_task(drive())
        watch_reason: list[HarnessStop] = []

        async def watcher():
            while not main.done():
                await asyncio.sleep(1.0)
                ctl = store.control(task_id)
                if ctl in ("pause", "cancel"):
                    watch_reason.append(HarnessStop("cancelled" if ctl == "cancel" else "paused",
                                                    f"{ctl} requested by user; in-flight call cancelled"))
                elif ctx.elapsed_total() >= ctx.limits.max_wall_seconds:
                    watch_reason.append(HarnessStop("paused", f"deadline: max_wall_seconds="
                                                              f"{ctx.limits.max_wall_seconds:.0f} reached during a call"))
                if watch_reason:
                    main.cancel()
                    return

        w = asyncio.create_task(watcher())
        try:
            await main
            result_status = "completed"
            snap_end = await bundle.agent.aget_state(config)
            final_messages = snap_end.values.get("messages", []) if snap_end and snap_end.values else []
        except HarnessStop as s:
            stop = s
        except asyncio.CancelledError:
            stop = watch_reason[0] if watch_reason else HarnessStop("paused", "interrupted (SIGINT / cancellation)")
            if not watch_reason:
                tracer.log("interrupted")
        except GraphRecursionError as exc:
            stop = HarnessStop("paused", f"recursion safety net reached: {str(exc)[:200]}")
        except Exception as exc:  # noqa: BLE001
            stop = HarnessStop("failed", f"{type(exc).__name__}: {str(exc)[:500]}")
            tracer.log("run_error", error=repr(exc)[:2000])
        finally:
            w.cancel()
            await bundle.stack.aclose()

    elapsed = time.monotonic() - t_start
    store.add_usage(task_id, wall_seconds=round(elapsed, 2))
    if stop is not None and store.get_task(task_id)["status"] == "completed":
        # complete_task already succeeded; only the closing answer was prevented. Keep "completed".
        tracer.log("stop_after_completion", reason=stop.reason)
        store.event(task_id, "stop_after_completion", {"reason": stop.reason})
        stop = None
    if stop is None and profile and profile.conversational and store.get_task(task_id)["status"] == "running":
        store.set_status(task_id, "idle", None)
        result_status = "idle"
        if profile.on_turn_end:
            profile.on_turn_end(ctx, final_messages)
    if stop is not None:
        store.set_status(task_id, stop.status, stop.reason)
        store.set_control(task_id, None)
        if profile and profile.on_stop:
            profile.on_stop(ctx, stop)
        partial = write_report(store, ws.root, task_id, "partial")
        tracer.log("run_stopped", status=stop.status, reason=stop.reason, detail=stop.detail, partial_report=partial)
        say(f"[{task_id}] {stop.status.upper()}: {stop.reason}\n  partial report: {partial}")
        result_status = stop.status
    elif result_status == "idle":
        say(f"[{task_id}] turn finished (idle, waiting for the next user message)")
    else:
        say(f"[{task_id}] COMPLETED. final report: reports/{task_id}/final_report.md")
    usage = store.usage(task_id)
    tracer.log("run_end", status=result_status, elapsed_s=round(elapsed, 1), usage=usage,
               total_tokens=store.total_tokens(task_id), compactions_total=len(store.compactions(task_id)))
    t = store.get_task(task_id)
    tracer.write_md(f"# {task_id} run {run_no}\n\n- status: {t['status']} ({t['stop_reason']})\n"
                    f"- elapsed: {elapsed:.0f}s\n- usage: {json.dumps(usage)}\n- total tokens: "
                    f"{store.total_tokens(task_id)}\n\n## Steps")
    store.close()
    return {"status": result_status, "reason": stop.reason if stop else None, "trace": str(tracer.jsonl)}
