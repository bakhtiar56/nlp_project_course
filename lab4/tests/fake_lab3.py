"""Policy-driven fake chat models for Lab 3 tests (no LLM; real tools, middleware, ES and MCP).

Each policy looks at the real state (workspace files, levels/, task store, last tool results)
and returns the next AIMessage, so the harness, tools and stores are exercised for real.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from langchain_core.messages import AIMessage, ToolMessage

from fake_llm import ScriptedSummarizer, _Base, call
from navsearch.levels import Levels, detect_structure

TOPIC_WORDS = [("storage", ["compaction", "sorted file", "b-tree", "memtable", "memory table", "segment", "columnar"]),
               ("checkpointing", ["checkpoint", "snapshot"]),
               ("search", ["index", "retrieval", "bm25", "query", "search"]),
               ("distributed", ["leader", "quorum", "replica", "consensus", "commit"]),
               ("ml", ["token", "model", "attention", "embedding", "agent"])]


def topic_of(text: str) -> str:
    t = text.lower()
    best = max(TOPIC_WORDS, key=lambda kv: sum(t.count(w) for w in kv[1]))
    return best[0] if sum(t.count(w) for w in best[1]) else "misc"


def heading_sections(lines: list[str]) -> list[dict]:
    heads = [h for h in detect_structure(lines)["headings"] if h["level"] <= 2] or [{"line": 1, "title": "Document"}]
    starts = [1] + [h["line"] for h in heads if h["line"] > 1]
    titles = [heads[0]["title"] if heads[0]["line"] == 1 else "Introduction"] + \
             [h["title"] for h in heads if h["line"] > 1]
    out = []
    for i, s in enumerate(starts):
        e = (starts[i + 1] - 1) if i + 1 < len(starts) else len(lines)
        if e >= s:
            out.append({"title": titles[i], "start_line": s, "end_line": e})
    return out


def last_tool_results(messages) -> list[dict]:
    out = []
    for m in reversed(messages):
        if isinstance(m, ToolMessage):
            try:
                out.append(json.loads(m.content))
            except Exception:  # noqa: BLE001
                out.append({"raw": str(m.content)})
        elif isinstance(m, AIMessage):
            break
    return list(reversed(out))


class PolicyModel(_Base):
    policy: object = None
    ctx: object = None

    def decide(self, messages) -> AIMessage:
        return self.policy(self.ctx, messages)


def factory(policy):
    def make(settings, ctx):
        return PolicyModel(policy=policy, ctx=ctx), ScriptedSummarizer()
    return make


# policies
def ingest_policy(ctx, messages):
    root = ctx.root
    src = ctx.task()["documents"][0]
    loaded = set(ctx.task()["loaded_skills"])
    if {"ingest_corpus", "organize_files"} - loaded:
        return AIMessage("", tool_calls=[call("load_skill", name="ingest_corpus"), call("load_skill", name="organize_files")])
    files = sorted(p for p in (root / src).rglob("*") if p.is_file())
    if files:
        calls = []
        for p in files[:8]:
            text = p.read_text(encoding="utf-8")
            topic = "unsorted" if not text.strip() else topic_of(text)
            rel = p.relative_to(root).as_posix()
            name = p.name if p.parent == root / src else f"{p.parent.name}_{p.name}"
            calls.append(call("move", source=rel, destination=f"data/{topic}/{name}"))
        return AIMessage("", tool_calls=calls)
    lv = Levels(ctx.workspace, ctx.catalog)
    todo = [r for r in lv.l0_records() if r["l1_status"] == "not_built" and r["n_lines"] > 0]
    if todo:
        calls = []
        for r in todo[:6]:
            lines = (root / r["path"]).read_text(encoding="utf-8").splitlines()
            calls.append(call("write_l1", document_id=r["document_id"], title=lines[0].lstrip("# ").strip() or r["title"],
                              description="Study notes.", summary=("Notes about " + " ".join(lines[0:3]))[:300].ljust(60, "."),
                              keywords=[], sections=heading_sections(lines)))
        return AIMessage("", tool_calls=calls)
    res = last_tool_results(messages)
    st = [r for r in res if r.get("tool") == "ingest_status"]
    if st and st[0].get("todo"):
        return AIMessage("", tool_calls=[call("index_levels", document_id=x["document_id"]) for x in st[0]["todo"][:8]])
    if st and not st[0].get("todo") and not st[0].get("files_left_in_source"):
        return AIMessage("", tool_calls=[call("finish_ingestion", report="Organized by topic (scripted test).")])
    if res and res[0].get("tool") == "finish_ingestion" and res[0].get("ok"):
        return AIMessage("Ingestion finished.")
    return AIMessage("", tool_calls=[call("ingest_status")])


def exhaustive_policy(ctx, messages, folder="storage", pattern="Known limitation"):
    st = ctx.store
    if not st.scope_items(ctx.task_id):
        return AIMessage("", tool_calls=[call("scope_open", folder=folder)])
    res = last_tool_results(messages)
    if res and res[0].get("tool") == "scope_next" and res[0].get("fragments"):
        calls = []
        for f in res[0]["fragments"]:
            for ln in f["text"].splitlines():
                body = ln.split(": ", 1)[1] if ": " in ln else ln
                if pattern in body:
                    calls.append(call("record_finding", fragment_id=f["fragment_id"], quote=body.strip(),
                                      finding="limitation", kind="limitation"))
        if calls:
            return AIMessage("", tool_calls=calls)
    if st.scope_counts(ctx.task_id)["pending"]:
        return AIMessage("", tool_calls=[call("scope_next")])
    tr = st.traversals(ctx.task_id)
    if not tr or not all(t["done"] for t in tr):
        cur = None
        if res and res[0].get("tool") == "grep_all":
            cur = res[0].get("next_cursor")
        if not tr or cur:
            return AIMessage("", tool_calls=[call("grep_all", pattern=pattern, cursor=cur)])
    if res and res[0].get("tool") == "finish_traversal" and res[0].get("ok"):
        return AIMessage("done")
    return AIMessage("", tool_calls=[call("finish_traversal", summary=f"{len(st.evidence(ctx.task_id))} findings")])


def deep_policy(ctx, messages):
    u = ctx.store.usage(ctx.task_id)
    res = last_tool_results(messages)
    if u.get("search_rounds", 0) == 0:
        return AIMessage("", tool_calls=[call("search_grep", pattern="ERR-CKPT-4471", level="L2"),
                                         call("search_vector", query="checkpoint schema version", level="L1")])
    if not ctx.store.evidence(ctx.task_id):
        hit = next((r for r in res if r.get("tool") == "search_grep"), None)
        if hit and hit.get("matches"):
            m = hit["matches"][0]
            return AIMessage("", tool_calls=[call("cite_evidence", fragment_id=m["fragment_id"], quote=m["text"],
                                                  claim="meaning of ERR-CKPT-4471")])
    if res and res[0].get("tool") == "finish_investigation" and res[0].get("ok"):
        return AIMessage("done")
    eid = ctx.store.evidence(ctx.task_id)[0]["evidence_id"]
    return AIMessage("", tool_calls=[call("finish_investigation", answer="ERR-CKPT-4471 = newer schema",
                                          conclusions=[{"statement": "schema mismatch", "evidence_ids": [eid]}],
                                          open_questions=[])])


def main_policy(ctx, messages):
    """Turn script by the user's text: 'exhaustive ...' -> delegate; 'status ...' -> subtask_status;
    'result X' -> subtask_result; otherwise grep + answer with a citation."""
    human = next((m for m in reversed(messages) if m.type == "human"), None)
    text = str(human.content) if human else ""
    res = last_tool_results(messages)
    after_human = messages and messages[-1].type != "human"
    if not after_human:
        if "exhaustive" in text:
            return AIMessage("", tool_calls=[call("delegate_exhaustive_search", assignment=text, folder="storage")])
        if text.strip().endswith("status?"):
            return AIMessage("", tool_calls=[call("subtask_status")])
        m = re.search(r"result (\S+)", text)
        if m:
            return AIMessage("", tool_calls=[call("subtask_result", task_id=m.group(1))])
        return AIMessage("", tool_calls=[call("search_grep", pattern="ERR-CKPT-4471", level="L2")])
    r = res[0] if res else {}
    if r.get("tool") == "search_grep" and r.get("matches"):
        mm = r["matches"][0]
        return AIMessage(f"It means a newer schema. Sources: [{mm['fragment_id']} L{mm['line']}-{mm['line']}]")
    return AIMessage("ok: " + json.dumps(r)[:300])
