"""Baseline (Lab 1 agent) vs harness on the same Scenario A input.

    python scripts/baseline_compare.py run-baseline      # runs the Lab 1-style agent once (real LLM)
    python scripts/baseline_compare.py compare TASK_ID   # writes traces/baseline/comparison.{json,md}

Baseline = the Lab 1 configuration: prebuilt create_agent, Lab 1 system prompt and file/catalog/skill
tools with Lab 1 limits (cat returns up to 20 000 chars, head/tail up to 2 000 lines), history kept
in full, no compaction, no output bounding, no budgets. A measuring middleware records every call;
a safety cap (not part of the baseline design) stops it at SAFETY_TOKENS / SAFETY_CALLS so it cannot
run away. It runs on a temporary copy of the workspace (MCP disabled for both comparisons' fairness
is NOT required: the harness run used MCP only optionally; noted in the report).
"""
from __future__ import annotations

import asyncio
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "traces" / "baseline"
SAFETY_TOKENS = 1_200_000
SAFETY_CALLS = 40

FACTS = {
    "K1": [r"\b21\b.*shard|7 primary"], "K2": [r"45 days"], "K3": [r"0\.904"], "K4": [r"k\s*=\s*60"],
    "K5": [r"14 March 2027"], "K6": [r"sqg-oncall|Search Quality Guild"], "K7": [r"1,?850"],
    "K8": [r"30 June 2027"],
}
DISPUTES = {"H-17": r"H-17|rank fusion.*(linear|interpolation)", "H-29": r"H-29|query-time expansion",
            "H-41": r"H-41|38 ?(%|percent)", "H-52": r"H-52|2\.1 ?(%|percent)", "V-3": r"V-3|31 ?ms"}


def score(text: str) -> dict:
    facts = {k: any(re.search(p, text, re.I | re.S) for p in pats) for k, pats in FACTS.items()}
    # a dispute counts only if a paragraph that mentions the claim also labels it DISPUTED
    paras = re.split(r"\n\s*\n|\n(?=[-*|#])", text)
    disputes = {k: any(re.search(p, para, re.I | re.S) and re.search(r"DISPUTED", para) and
                       not re.search(r"not disputed", para, re.I) for para in paras)
                for k, p in DISPUTES.items()}
    return {"facts_found": sum(facts.values()), "facts": facts, "disputes_found": sum(disputes.values()),
            "disputes": disputes}


def task_text() -> str:
    sh = (ROOT / "scripts" / "scenario_a.sh").read_text(encoding="utf-8")
    goal = re.search(r'--goal "([^"]+)"', sh).group(1)
    cons = re.findall(r'--constraint "([^"]+)"', sh)
    return goal + "\nConstraints:\n" + "\n".join(f"{i}. {c}" for i, c in enumerate(cons, 1)) + \
        "\nThe documents are in data/search/. Give the full overview in your final answer."


async def run_baseline():
    import organizer.tools as otools
    from langchain.agents import create_agent
    from langchain.agents.middleware import AgentMiddleware
    from langchain_core.messages import AIMessage, HumanMessage
    from organizer.agent import ToolExceptionToObservation, make_llm
    from organizer.catalog import Catalog
    from organizer.config import load_settings
    from organizer.prompt import build_system_prompt
    from organizer.skills import SkillRegistry
    from organizer.workspace import Workspace
    from harness.tokens import estimate_messages, estimate_text, estimate_tools

    otools.CAT_MAX_CHARS = 10 ** 12   # Lab 1 behaviour: cat returns the first 20 000 chars
    otools.MAX_LINES = 2_000
    s = load_settings()
    tmp = Path(tempfile.mkdtemp()) / "root"
    shutil.copytree(ROOT / "workspace", tmp, ignore=shutil.ignore_patterns(".harness", "reports", "web"))
    ws = Workspace(tmp)
    cat = Catalog(ws)
    skills = SkillRegistry(s.skills_dir)
    tools = [t for t in otools.build_file_tools(ws, cat) if t.name != "web_fetch"] + \
        otools.build_catalog_tools(ws, cat) + [otools.build_skill_tool(skills)]
    prompt = build_system_prompt(skills.metadata_block(), "UNAVAILABLE (baseline run without MCP)")
    calls: list[dict] = []

    class Measure(AgentMiddleware):
        async def awrap_model_call(self, request, handler):
            used = sum(c["input"] + c["output"] for c in calls)
            if used >= SAFETY_TOKENS or len(calls) >= SAFETY_CALLS:
                raise RuntimeError(f"safety cap reached (tokens {used}, calls {len(calls)})")
            est = estimate_text(prompt) + estimate_messages(request.messages) + estimate_tools(request.tools)
            t0 = time.time()
            resp = await handler(request)
            ai = next(m for m in reversed(resp.result) if isinstance(m, AIMessage))
            um = ai.usage_metadata or {}
            calls.append({"estimate": est, "input": um.get("input_tokens", 0), "output": um.get("output_tokens", 0),
                          "messages": len(request.messages), "seconds": round(time.time() - t0, 1),
                          "tool_calls": [tc["name"] for tc in ai.tool_calls]})
            print(f"  call {len(calls)}: input {calls[-1]['input']} tokens, tools {calls[-1]['tool_calls']}", flush=True)
            return resp

    agent = create_agent(model=make_llm(s), tools=tools, system_prompt=prompt,
                         middleware=[Measure(), ToolExceptionToObservation()], name="lab1_baseline")
    t0 = time.time()
    final, error, tool_results = "", None, []
    try:
        res = await agent.ainvoke({"messages": [HumanMessage(task_text())]}, {"recursion_limit": 2 * SAFETY_CALLS + 5})
        msgs = res["messages"]
        final = next((m.content for m in reversed(msgs) if isinstance(m, AIMessage) and not m.tool_calls), "")
        tool_results = [len(str(m.content)) for m in msgs if m.type == "tool"]
    except Exception as e:  # noqa: BLE001
        error = f"{type(e).__name__}: {str(e)[:400]}"
    out = {"design": "Lab 1 agent: create_agent + Lab 1 tools/limits/prompt, full history, no harness",
           "elapsed_s": round(time.time() - t0, 1), "error": error, "model_calls": len(calls),
           "tool_calls": sum(len(c["tool_calls"]) for c in calls),
           "input_tokens": sum(c["input"] for c in calls), "output_tokens": sum(c["output"] for c in calls),
           "peak_input_tokens": max((c["input"] for c in calls), default=0),
           "largest_tool_result_chars": max(tool_results, default=None), "calls": calls,
           "final_answer": final, "score": score(final)}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "baseline_run.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in out.items() if k not in ("calls", "final_answer")}, indent=1))
    shutil.rmtree(tmp.parent, ignore_errors=True)


def compare(task_id: str):
    from harness.runner import open_store
    b = json.loads((OUT / "baseline_run.json").read_text(encoding="utf-8"))
    st = open_store(ROOT / "workspace")
    t, u = st.get_task(task_id), st.usage(task_id)
    rep = ROOT / "workspace" / "reports" / task_id
    text = "".join((rep / f).read_text(encoding="utf-8") for f in ("overview.md",) if (rep / f).exists())
    llm = st.q("SELECT data FROM usage_events WHERE task_id=? AND kind='llm'", task_id)
    peak = max((json.loads(r["data"])["input"] for r in llm), default=0)
    h = {"status": t["status"], "runs": t["runs"], "model_calls": u["llm_calls"], "tool_calls": u["tool_calls"],
         "input_tokens": u["llm_input_tokens"] + u["compaction_input_tokens"],
         "output_tokens": u["llm_output_tokens"] + u["compaction_output_tokens"], "peak_input_tokens": peak,
         "compactions": len(st.compactions(task_id)), "elapsed_s": round(u["wall_seconds"], 1),
         "evidence": len(st.evidence(task_id)), "score": score(text)}
    rows = [("success", f"{t['status']} (criteria checked)", "answer produced" if b["final_answer"] and not b["error"] else f"no ({b['error']})"),
            ("peak context (actual input tokens)", h["peak_input_tokens"], b["peak_input_tokens"]),
            ("total tokens in/out", f"{h['input_tokens']}/{h['output_tokens']}", f"{b['input_tokens']}/{b['output_tokens']}"),
            ("model calls / tool calls", f"{h['model_calls']}/{h['tool_calls']}", f"{b['model_calls']}/{b['tool_calls']}"),
            ("time (s)", h["elapsed_s"], b["elapsed_s"]),
            ("KEY FACTs K1-K8 in result", f"{h['score']['facts_found']}/8", f"{b['score']['facts_found']}/8"),
            ("disputed claims identified (5)", f"{h['score']['disputes_found']}/5", f"{b['score']['disputes_found']}/5"),
            ("compactions", h["compactions"], 0), ("evidence records (verified quotes)", h["evidence"], 0)]
    md = ["# Baseline (Lab 1 agent) vs harness, same Scenario A input", "",
          "| metric | harness | baseline |", "|---|---|---|"] + [f"| {a} | {b_} | {c} |" for a, b_, c in rows]
    md += ["", f"Harness facts: {h['score']['facts']}", f"Harness disputes: {h['score']['disputes']}",
           f"Baseline facts: {b['score']['facts']}", f"Baseline disputes: {b['score']['disputes']}", ""]
    (OUT / "comparison.json").write_text(json.dumps({"harness": h, "baseline": {k: v for k, v in b.items()
                                                                                 if k != "calls"}}, indent=1), encoding="utf-8")
    (OUT / "comparison.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    if sys.argv[1] == "run-baseline":
        asyncio.run(run_baseline())
    else:
        compare(sys.argv[2])
