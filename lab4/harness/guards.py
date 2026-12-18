"""Code-level guardrails as create_agent middleware (no prompt-only rules).

Integration points in the prebuilt graph (langchain.agents.create_agent):
  RunGuard.abefore_model     node "RunGuard.before_model"   - before EVERY model call: pause /
                              cancel / deadline / step and token budget checks.
  CompactionMiddleware        node "Compaction.before_model" - see compaction.py.
  ModelGuard.awrap_model_call wraps the model call itself     - final window check on the exact
                              request (system + messages + tool schemas + output reservation),
                              budget reservation, timeout, finite retries with backoff, usage
                              reconciliation.
  ToolGuard.awrap_tool_call   wraps EVERY tool call (file, harness, web and MCP tools) - tool-call
                              budget, cancellation, timeout, per-result and per-step output bounds
                              with offloading to artifacts.
"""
from __future__ import annotations

import asyncio
import json

import httpx
import openai
from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import AIMessage, ToolMessage

from .context import CURRENT_RESULT_CAP, HarnessContext, HarnessStop
from .tokens import estimate_messages, estimate_text, estimate_tools, truncate_to_tokens, with_margin
from .trace import preview

RETRYABLE_LLM = (asyncio.TimeoutError, openai.APITimeoutError, openai.APIConnectionError,
                 openai.RateLimitError, openai.InternalServerError, httpx.TransportError)


def budget_snapshot(ctx: HarnessContext) -> dict:
    u, lim = ctx.store.usage(ctx.task_id), ctx.limits
    return {
        "tokens": f"{ctx.store.total_tokens(ctx.task_id)}/{lim.max_total_tokens}",
        "model_calls": f"{u['llm_calls']}/{lim.max_model_calls}",
        "tool_calls": f"{u['tool_calls']}/{lim.max_tool_calls}",
        "search_calls": f"{u['search_calls']}/{lim.max_search_calls}",
        "http_requests": f"{u['http_requests']}/{lim.max_http_requests}",
        "download_bytes": f"{u['download_bytes']}/{lim.max_download_bytes}",
        "wall_seconds": f"{ctx.elapsed_total():.0f}/{lim.max_wall_seconds:.0f}",
    }


def check_run_allowed(ctx: HarnessContext, where: str) -> None:
    """Shared stop checks (pause/cancel request, deadline, step and token budget)."""
    if ctx.stop_requested:
        raise ctx.stop_requested
    control = ctx.store.control(ctx.task_id)
    if control == "cancel":
        raise HarnessStop("cancelled", f"cancelled by user (detected {where})")
    if control == "pause":
        raise HarnessStop("paused", f"paused by user (detected {where})")
    lim, u = ctx.limits, ctx.store.usage(ctx.task_id)
    if ctx.elapsed_total() >= lim.max_wall_seconds:
        raise HarnessStop("paused", f"deadline: task active time {ctx.elapsed_total():.0f}s reached "
                                    f"max_wall_seconds={lim.max_wall_seconds:.0f}")
    if u["llm_calls"] >= lim.max_model_calls:
        raise HarnessStop("paused", f"budget: model calls {u['llm_calls']}/{lim.max_model_calls} used")
    left, who = ctx.store.token_headroom(ctx.task_id)
    if left < lim.output_reservation:
        raise HarnessStop("paused", f"budget: {left} tokens left in the budget of task {who}; not enough for "
                                    f"even an output reservation")


class RunGuard(AgentMiddleware):
    name = "RunGuard"

    def __init__(self, ctx: HarnessContext):
        super().__init__()
        self.ctx = ctx

    async def abefore_model(self, state, runtime):
        check_run_allowed(self.ctx, "before model call")
        return None

    def before_model(self, state, runtime):  # sync path (tests)
        check_run_allowed(self.ctx, "before model call")
        return None


class ModelGuard(AgentMiddleware):
    name = "ModelGuard"

    def __init__(self, ctx: HarnessContext):
        super().__init__()
        self.ctx = ctx

    def measure(self, request) -> dict:
        lim = self.ctx.limits
        sys_t = estimate_text(request.system_message.content if request.system_message else "")
        msg_t = estimate_messages(request.messages)
        tool_t = estimate_tools(request.tools)
        raw = sys_t + msg_t + tool_t
        est = with_margin(raw, lim.estimation_margin)
        return {"system_tokens": sys_t, "message_tokens": msg_t, "tool_schema_tokens": tool_t,
                "raw_estimate": raw, "estimate_with_margin": est, "output_reservation": lim.output_reservation,
                "admissible_input": lim.admissible_input, "working_context_limit": lim.working_context_limit,
                "model_context_window": lim.model_context_window, "messages": len(request.messages)}

    async def awrap_model_call(self, request, handler):
        ctx, lim = self.ctx, self.ctx.limits
        m = self.measure(request)
        fixed = with_margin(m["system_tokens"] + m["tool_schema_tokens"], lim.estimation_margin)
        if fixed > lim.admissible_input:
            raise HarnessStop("failed", f"context: fixed prompt content (system prompt + tool schemas = {fixed} "
                                        f"tokens) cannot fit the admissible input {lim.admissible_input}", m)
        if m["estimate_with_margin"] > lim.admissible_input:
            ctx.tracer.log("window_refused", **m)
            raise HarnessStop("paused", f"context: request of ~{m['estimate_with_margin']} tokens exceeds admissible "
                                        f"input {lim.admissible_input} even after compaction; refusing to send", m)
        reserve = m["estimate_with_margin"] + lim.output_reservation
        total = ctx.store.total_tokens(ctx.task_id)
        left, who = ctx.store.token_headroom(ctx.task_id)
        if reserve > left:
            raise HarnessStop("paused", f"budget: next call needs a reservation of {reserve} tokens but only "
                                        f"{left} remain (budget of task {who})",
                              {"reserve": reserve, "used": total, "limited_by": who})
        ok, u = ctx.store.try_consume(ctx.task_id, "llm_calls", lim.max_model_calls)
        if not ok:
            raise HarnessStop("paused", f"budget: model calls {u['llm_calls']}/{lim.max_model_calls} used"
                              + (f" (parent {u['blocked_by']}: {u['parent_used']}/{u['parent_limit']})"
                                 if u.get("blocked_by") else ""))
        step = u["llm_calls"]
        ctx.tracer.log("window_check", step=step, reserve=reserve, tokens_used_before=total, **m)

        attempt = 0
        while True:
            try:
                resp = await asyncio.wait_for(handler(request), timeout=lim.llm_timeout_s)
            except RETRYABLE_LLM as exc:
                # A failed attempt is charged with its estimated input (the provider may have billed it).
                ctx.store.add_usage(ctx.task_id, llm_failed_calls=1, llm_input_tokens=m["estimate_with_margin"])
                err = f"{type(exc).__name__}: {str(exc)[:200]}"
                ctx.tracer.log("llm_attempt_failed", step=step, attempt=attempt + 1, error=err,
                               charged_tokens=m["estimate_with_margin"])
                if attempt >= lim.max_retries:
                    raise HarnessStop("paused", f"retries exhausted: model call failed {attempt + 1} times "
                                                f"(last: {err})")
                if reserve > ctx.store.token_headroom(ctx.task_id)[0]:
                    raise HarnessStop("paused", "budget: no tokens left for another retry of the model call")
                await asyncio.sleep(lim.backoff_base_s * (2 ** attempt))
                attempt += 1
                continue
            except openai.BadRequestError as exc:
                ctx.store.add_usage(ctx.task_id, llm_failed_calls=1)
                raise HarnessStop("failed", f"model rejected the request: {str(exc)[:300]}")
            break

        ai = next((x for x in reversed(resp.result) if isinstance(x, AIMessage)), None)
        um = (ai.usage_metadata or {}) if ai else {}
        actual_in = um.get("input_tokens") or m["estimate_with_margin"]
        actual_out = um.get("output_tokens") or estimate_text(str(ai.content) if ai else "")
        ctx.store.add_usage(ctx.task_id, llm_input_tokens=actual_in, llm_output_tokens=actual_out,
                            peak_input_tokens=actual_in)
        ctx.store.usage_event(ctx.task_id, "llm", {"step": step, "estimate": m["estimate_with_margin"],
                                                    "raw_estimate": m["raw_estimate"], "input": actual_in,
                                                    "output": actual_out, "attempts": attempt + 1})
        calls = [tc["name"] for tc in (ai.tool_calls if ai else [])]
        ctx.tracer.log("model_call", step=step, estimate=m["estimate_with_margin"], raw_estimate=m["raw_estimate"],
                       actual_input=actual_in, actual_output=actual_out,
                       estimate_over_actual=round(m["raw_estimate"] / actual_in, 3) if actual_in else None,
                       attempts=attempt + 1, tool_calls=calls,
                       finish=(ai.response_metadata or {}).get("finish_reason") if ai else None,
                       text=preview(ai.content if ai else "", 400))
        ctx.tracer.note(f"- step {step}: input ~{m['estimate_with_margin']} est / {actual_in} actual "
                        f"(limit {lim.admissible_input}), output {actual_out}, calls: {', '.join(calls) or '-'}")
        return resp


def _render_for_artifact(content: str) -> str:
    """Turn a JSON tool result into line-oriented text so read_artifact line ranges are useful."""
    try:
        obj = json.loads(content)
    except (ValueError, TypeError):
        return content
    out: list[str] = []

    def walk(v, indent: str, key: str | None):
        prefix = f"{indent}{key}: " if key is not None else indent
        if isinstance(v, dict):
            out.append(f"{indent}{key}:" if key is not None else f"{indent}{{")
            for k, x in v.items():
                walk(x, indent + "  ", k)
        elif isinstance(v, list):
            out.append(f"{prefix}[{len(v)} items]")
            for i, x in enumerate(v):
                if isinstance(x, (dict, list)):
                    s = json.dumps(x, ensure_ascii=False)
                    if len(s) <= 300:
                        out.append(f"{indent}  - {s}")
                    else:
                        walk(x, indent + "  ", f"[{i}]")
                else:
                    walk(x, indent + "  ", f"[{i}]")
        elif isinstance(v, str) and "\n" in v:
            out.append(f"{prefix}|")
            out.extend(indent + "  " + line for line in v.splitlines())
        else:
            out.append(prefix + (v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)))

    walk(obj, "", None)
    return "\n".join(out)


class ToolGuard(AgentMiddleware):
    name = "ToolGuard"

    def __init__(self, ctx: HarnessContext):
        super().__init__()
        self.ctx = ctx

    def _msg(self, call, body: dict, status="error") -> ToolMessage:
        return ToolMessage(content=json.dumps(body, ensure_ascii=False), tool_call_id=call["id"],
                           name=call["name"], status=status)

    @staticmethod
    def _calls_in_step(state) -> int:
        msgs = state.get("messages", []) if isinstance(state, dict) else []
        for m in reversed(msgs):
            if isinstance(m, AIMessage):
                return max(1, len(m.tool_calls or []))
        return 1

    def bound(self, call, content: str, cap_tokens: int) -> tuple[str, dict]:
        tokens = estimate_text(content)
        info = {"result_tokens": tokens, "cap_tokens": cap_tokens, "offloaded": False}
        if tokens <= cap_tokens:
            return content, info
        rendered = _render_for_artifact(content)
        art_id, created = self.ctx.artifacts.save(rendered, "tool_output",
                                                  {"tool": call["name"], "args": call.get("args"),
                                                   "tool_call_id": call["id"]})
        self.ctx.store.add_usage(self.ctx.task_id, offloaded_outputs=1)
        n_lines = rendered.count("\n") + 1
        # the preview shrinks (down to nothing) until the pointer message fits the cap
        budget = max(0, cap_tokens - 260)
        while True:
            shown = truncate_to_tokens(rendered, budget) if budget > 0 else ""
            body = {"ok": True, "tool": call["name"], "offloaded": True, "artifact_id": art_id,
                    "full_size_chars": len(content), "approx_tokens": tokens, "artifact_lines": n_lines,
                    "shown": f"first {len(shown)} of {len(rendered)} chars of the line-rendered result",
                    "preview": shown,
                    "read_more": (f"The full result is saved. Use read_artifact('{art_id}', start_line, end_line) "
                                  f"(lines 1-{n_lines}) or grep_artifact('{art_id}', pattern). Nothing was discarded.")}
            out = json.dumps(body, ensure_ascii=False)
            if estimate_text(out) <= cap_tokens or budget == 0:
                break
            budget = int(budget * 0.85) if budget > 40 else 0
        if estimate_text(out) > cap_tokens:  # very small cap: pointer only
            out = json.dumps({"ok": True, "offloaded": True, "artifact_id": art_id, "lines": n_lines,
                              "read_more": "read_artifact(id, start_line, end_line) or grep_artifact(id, pattern)"})
        info.update(offloaded=True, artifact_id=art_id, artifact_created=created, returned_tokens=estimate_text(out))
        return out, info

    READ_TOOLS = {"read_pages", "read_lines", "read_artifact", "grep_artifact", "search_document", "grep", "cat",
                  "head", "tail", "doc_outline", "web_fetch", "web_search",
                  # Lab 3 navigation/search (scope_next is not a read here: an exhaustive scan legitimately
                  # reads many fragments without findings; its completeness is enforced by the registry)
                  "l1_open", "l2_read", "search_fulltext", "search_grep", "search_vector"}
    PROGRESS_TOOLS = {"record_evidence", "write_section", "complete_task",
                      "cite_evidence", "record_finding", "write_l1", "index_levels", "move", "finish_investigation",
                      "finish_traversal", "finish_ingestion", "record_topic", "finish_topics"}

    def progress_monitor(self, tool: str, content: str, status: str) -> str:
        """Detect repeated reading without new evidence: bounded strategy change (a notice in the
        tool result), then a stop with a reason. Counter is persisted (survives restarts)."""
        ctx, lim = self.ctx, self.ctx.limits
        if tool == "record_evidence" and status != "error" and '"created": true' in content:
            ctx.store.add_usage(ctx.task_id, evidence_since_section=1)
        if tool == "write_section" and status != "error" and '"ok": true' in content[:30]:
            ctx.store.add_usage(ctx.task_id, evidence_since_section=-ctx.store.usage(ctx.task_id).get("evidence_since_section", 0))
        if tool in self.PROGRESS_TOOLS and status != "error" and '"ok": true' in content[:30]:
            ctx.store.add_usage(ctx.task_id, reads_since_progress=-ctx.store.usage(ctx.task_id).get("reads_since_progress", 0))
            return content
        if tool not in self.READ_TOOLS:
            return content
        n = ctx.store.add_usage(ctx.task_id, reads_since_progress=1)["reads_since_progress"]
        if n >= lim.reads_without_progress_stop:
            ctx.stop_requested = HarnessStop("paused", f"no progress: {n} read/search calls without recording "
                                                       "evidence or writing the overview")
            ctx.tracer.log("progress_stop", reads_since_progress=n)
        elif n >= lim.reads_without_progress_notice and n % 5 == 0:
            ctx.tracer.log("progress_notice", reads_since_progress=n)
            content = (f"[HARNESS NOTICE] {n} read/search calls since the last record_evidence/write_section. "
                        "Record what you have found now (record_evidence with exact quotes, then write_section) "
                        "before reading more; read content is lost at the next compaction. At "
                        f"{lim.reads_without_progress_stop} the task pauses for lack of progress. ") + content
        return content

    async def awrap_tool_call(self, request, handler):
        ctx, lim, call = self.ctx, self.ctx.limits, request.tool_call
        control = ctx.store.control(ctx.task_id)
        if control in ("pause", "cancel") or ctx.stop_requested:
            ctx.tracer.log("tool_skipped", tool=call["name"], reason=control or ctx.stop_requested.reason)
            return self._msg(call, {"ok": False, "tool": call["name"], "error": {
                "code": "STOPPING", "message": f"Task {control or 'stop'} requested; tool not executed."}})
        if call["name"] in self.READ_TOOLS | {"record_evidence"}:
            es = ctx.store.usage(ctx.task_id).get("evidence_since_section", 0)
            if es >= lim.evidence_per_section_gate:
                ctx.tracer.log("section_gate", tool=call["name"], evidence_since_section=es)
                return self._msg(call, {"ok": False, "tool": call["name"], "error": {
                    "code": "WRITE_SECTION_FIRST", "message": f"Not executed: {es} evidence records since the last "
                    "write_section. Build the overview incrementally: write (or update) a section from the evidence "
                    "you have (list_evidence), then continue."}})
        if call["name"] in self.READ_TOOLS:
            n = ctx.store.usage(ctx.task_id).get("reads_since_progress", 0)
            if n >= lim.reads_without_progress_block:
                n = ctx.store.add_usage(ctx.task_id, reads_since_progress=1)["reads_since_progress"]
                if n >= lim.reads_without_progress_stop:
                    ctx.stop_requested = HarnessStop("paused", f"no progress: {n} read/search attempts without "
                                                               "recording evidence or writing the overview")
                ctx.tracer.log("read_blocked", tool=call["name"], reads_since_progress=n)
                return self._msg(call, {"ok": False, "tool": call["name"], "error": {
                    "code": "RECORD_FIRST", "message": f"Not executed: {n} reads since evidence was last recorded. "
                    "Record the evidence you already read first (your evidence tool: record_evidence / cite_evidence / "
                    "record_finding, with exact quotes) or write a section; reading is unblocked after that."}})
        ok, u = ctx.store.try_consume(ctx.task_id, "tool_calls", lim.max_tool_calls)
        if not ok:
            ctx.store.add_usage(ctx.task_id, tool_calls_refused=1)
            ctx.stop_requested = HarnessStop("paused", f"budget: tool calls {u['tool_calls']}/{lim.max_tool_calls} used")
            ctx.tracer.log("tool_refused", tool=call["name"], reason="tool-call budget exhausted")
            return self._msg(call, {"ok": False, "tool": call["name"], "error": {
                "code": "BUDGET_EXHAUSTED", "message": "Tool-call budget exhausted; not executed. The task will pause."}})
        n_calls = self._calls_in_step(request.state)
        cap = min(lim.max_tool_result_tokens, lim.max_step_tool_tokens // n_calls)
        ctx.tracer.log("tool_call", tool=call["name"], call_id=call["id"], args=preview(call.get("args"), 400),
                       calls_in_step=n_calls, cap_tokens=cap)
        cap_token = CURRENT_RESULT_CAP.set(cap)
        try:
            msg = await asyncio.wait_for(handler(request), timeout=lim.tool_timeout_s)
        except asyncio.TimeoutError:
            ctx.tracer.log("tool_timeout", tool=call["name"], timeout_s=lim.tool_timeout_s)
            return self._msg(call, {"ok": False, "tool": call["name"], "error": {
                "code": "TOOL_TIMEOUT", "message": f"Tool exceeded {lim.tool_timeout_s:.0f}s and was abandoned. "
                "Its effect (if any) is unknown; tools are idempotent, so it is safe to check and retry."}})
        finally:
            CURRENT_RESULT_CAP.reset(cap_token)
        if not isinstance(msg, ToolMessage):
            return msg  # Command objects (not used here) pass through
        content = msg.content if isinstance(msg.content, str) else json.dumps(msg.content, ensure_ascii=False, default=str)
        if msg.status == "error" and content.startswith("Error invoking tool") and " with error:" in content:
            # Lab 3: ToolNode's argument-validation text echoes all kwargs BEFORE the reason; a long
            # argument (e.g. a final answer) pushed the reason past the output cap, so the model never
            # saw it. Keep only the reason.
            reason = content.rsplit(" with error:", 1)[1].replace("Please fix the error and try again.", "").strip()
            content = json.dumps({"ok": False, "tool": call["name"], "error": {
                "code": "INVALID_ARGUMENTS", "message": reason[:1500],
                "hint": "fix the listed argument types/fields and call the tool again"}}, ensure_ascii=False)
            msg = ToolMessage(content=content, tool_call_id=msg.tool_call_id, name=msg.name, status="error", id=msg.id)
        content = self.progress_monitor(call["name"], content, msg.status)
        bounded, info = self.bound(call, content, cap)
        if bounded is not content:
            msg = ToolMessage(content=bounded, tool_call_id=msg.tool_call_id, name=msg.name,
                              status=msg.status, id=msg.id)
        ctx.tracer.log("tool_result", tool=call["name"], call_id=call["id"], status=msg.status, **info,
                       preview=preview(bounded, 500))
        flag = f" → offloaded {info['artifact_id']} ({info['result_tokens']} tok > cap {cap})" if info["offloaded"] else ""
        ctx.tracer.note(f"  - {call['name']}({preview(call.get('args'), 120)}) {msg.status}{flag}")
        return msg
