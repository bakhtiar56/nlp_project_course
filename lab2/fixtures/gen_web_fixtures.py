"""Generate the offline web fixtures for Scenario B load testing (deterministic, seed 7).

    python fixtures/gen_web_fixtures.py
Writes fixtures/web/site/articles/<slug>.html (served by fixtures/web_server.py) and
fixtures/search/corpus.json (the fixed search index, >= 50 URLs incl. duplicates and special cases).
"""
from __future__ import annotations

import html
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:8765"
RNG = random.Random(7)

APPROACHES = [
    ("full-context-history", "Keeping the full conversation history in context",
     "the simplest state store is the prompt itself: every turn is replayed",
     ["cost grows linearly with every turn", "the history eventually exceeds the context window", "irrelevant turns dilute attention"]),
    ("rolling-summaries", "Rolling summaries as agent memory",
     "older turns are periodically replaced by a model-written summary",
     ["details dropped by a summary cannot be recovered", "summaries can introduce hallucinated facts", "each summarization call costs tokens"]),
    ("vector-memory", "Vector stores as long-term agent memory",
     "past observations are embedded and retrieved by similarity",
     ["similar but wrong memories are retrieved", "no notion of recency or supersession", "embedding drift after model upgrades"]),
    ("key-value-scratchpad", "Key-value scratchpads for agent state",
     "the agent writes named values it can read back exactly",
     ["the agent must decide what to store", "no history of changes", "schema-less values become inconsistent"]),
    ("sqlite-checkpoints", "SQLite checkpointing for single-process agents",
     "the graph state is serialized after each step into a local SQLite file",
     ["single writer limits concurrency", "local file is lost with the machine", "checkpoints alone do not give exactly-once side effects"]),
    ("postgres-checkpoints", "PostgreSQL checkpointers for production agents",
     "a relational database stores checkpoints for many threads and workers",
     ["operational overhead of a database", "large states make writes slow", "schema migrations across agent versions"]),
    ("redis-state", "Redis for fast ephemeral agent state",
     "in-memory keys hold the working state with optional persistence",
     ["data loss on crash without AOF persistence", "memory cost for large histories", "TTL expiry can silently drop state"]),
    ("event-sourcing", "Event sourcing for agent runs",
     "every action and observation is appended to an immutable log and state is rebuilt by replay",
     ["replay of long logs is slow without snapshots", "external side effects are not replayable", "log schema evolution is hard"]),
    ("filesystem-memory", "File-system memory and artifact offloading",
     "large tool outputs and notes are written to files and referenced by path",
     ["the agent needs tools to read files back selectively", "files diverge from the conversation state", "disk quotas are needed"]),
    ("knowledge-graphs", "Knowledge graphs as structured agent memory",
     "entities and relations extracted from interactions are stored as a graph",
     ["extraction errors propagate", "graph maintenance is expensive", "queries need a separate language"]),
    ("episodic-memory", "Episodic memory of past tasks",
     "completed episodes are stored with outcomes for reuse in similar tasks",
     ["episodes from different contexts mislead", "storage grows without pruning", "evaluation of usefulness is unclear"]),
    ("task-ledgers", "Structured task ledgers and progress tracking",
     "a durable record of goal, plan, status and evidence is kept outside the prompt",
     ["the agent must update the ledger reliably", "ledger and history can disagree", "requires an explicit schema"]),
    ("durable-execution", "Durable execution engines for agent workflows",
     "a workflow engine persists every step and retries activities deterministically",
     ["workflow code must be deterministic", "LLM calls are non-deterministic activities", "added infrastructure"]),
    ("crdt-shared-state", "CRDTs for shared multi-agent state",
     "conflict-free replicated data types merge concurrent updates from several agents",
     ["limited data types", "metadata overhead", "semantic conflicts are not resolved"]),
    ("object-storage-artifacts", "Object storage for large agent artifacts",
     "blobs such as downloaded pages and reports live in object storage with content hashes",
     ["eventual consistency on some providers", "needs lifecycle policies", "access control per artifact"]),
]
ANGLES = ["overview", "limitations", "benchmarks", "case-study"]


def article(slug, title, mech, limits, angle, links):
    paras = [f"<p>This {angle.replace('-', ' ')} article discusses {title.lower()}. In this approach {mech}.</p>"]
    for _ in range(RNG.randint(3, 5)):
        n = RNG.choice([3, 5, 12, 40, 120])
        paras.append(f"<p>In a test with {n} long-running tasks, teams measured resume success of "
                     f"{RNG.randint(55, 99)} percent and an average of {RNG.randint(2, 60)}k context tokens per step. "
                     f"The authors argue that {mech} works best when combined with "
                     f"{RNG.choice([a[1].lower() for a in APPROACHES])}.</p>")
    lim_items = "".join(f"<li>{html.escape(x[0].upper() + x[1:])}.</li>" for x in limits)
    paras.append(f"<h2>Limitations</h2><ul>{lim_items}</ul>")
    paras.append(f"<p>Unverified claim: {title} {RNG.choice(['scales to thousands of concurrent agents', 'eliminates context overflow', 'guarantees exactly-once tool effects'])}; "
                 f"no public benchmark supports this yet.</p>")
    nav = "".join(f'<li><a href="{BASE}/articles/{l}.html">{html.escape(t)}</a></li>' for l, t in links)
    return (f"<!doctype html><html><head><title>{html.escape(title)} — {angle}</title>"
            f"<script>var tracking=1;</script><style>body{{font-family:serif}}</style></head><body>"
            f"<nav><a href='{BASE}/'>Home</a></nav><h1>{html.escape(title)} ({angle})</h1>{''.join(paras)}"
            f"<h2>Related</h2><ul>{nav}</ul><footer>Fixture site for Lab 2 tests.</footer></body></html>")


def main():
    site = HERE / "web" / "site" / "articles"
    site.mkdir(parents=True, exist_ok=True)
    results = []
    pages = []
    for i, (key, title, mech, limits) in enumerate(APPROACHES):
        for angle in ANGLES[:3]:
            slug = f"{key}-{angle}"
            pages.append((slug, f"{title}", mech, limits, angle, key))
    for slug, title, mech, limits, angle, key in pages:
        others = RNG.sample([p for p in pages if p[0] != slug], 3)
        (site / f"{slug}.html").write_text(article(slug, title, mech, limits, angle,
                                                   [(o[0], f"{o[1]} ({o[4]})") for o in others]), encoding="utf-8")
        results.append({"url": f"{BASE}/articles/{slug}.html", "title": f"{title} ({angle})",
                        "snippet": f"{mech[0].upper() + mech[1:]}. Limitations: {limits[0]}.",
                        "keywords": ["agent", "state", "memory", "storage", key.replace("-", " "), angle, "llm"]})
    first = results[0]["url"]
    second = results[3]["url"]
    third = results[6]["url"]
    specials = [
        {"url": first + "?utm_source=newsletter", "title": results[0]["title"] + " (newsletter)", "snippet": results[0]["snippet"], "keywords": ["agent", "state", "history", "duplicate"]},
        {"url": second.replace(".html", ".html#limitations"), "title": results[3]["title"], "snippet": results[3]["snippet"], "keywords": ["agent", "memory", "summaries", "duplicate"]},
        {"url": third.replace("http://127.0.0.1:8765", "HTTP://127.0.0.1:8765"), "title": results[6]["title"] + " (mirror)", "snippet": results[6]["snippet"], "keywords": ["agent", "vector", "memory", "duplicate"]},
        {"url": f"{BASE}/old/durable-execution", "title": "Durable execution for agents (moved)", "snippet": "Workflow engines persist every agent step; this page has moved.", "keywords": ["agent", "state", "durable", "execution", "workflow", "checkpoint"]},
        {"url": f"{BASE}/loop/a", "title": "Agent state FAQ (mirror loop)", "snippet": "Frequently asked questions about agent state storage.", "keywords": ["agent", "state", "storage", "faq"]},
        {"url": f"{BASE}/articles/agent-state-in-the-cloud.html", "title": "Agent state in the cloud (unavailable)", "snippet": "Comparing managed state stores for LLM agents.", "keywords": ["agent", "state", "storage", "cloud", "comparison"]},
        {"url": f"{BASE}/articles/removed-post.html", "title": "Why agents forget (removed)", "snippet": "Memory loss in long-running LLM agents.", "keywords": ["agent", "memory", "forget", "limitations"]},
        {"url": f"{BASE}/articles/flaky-crdt-notes.html", "title": "CRDT notes for multi-agent state (flaky host)", "snippet": "Conflict-free replicated state for agent teams.", "keywords": ["agent", "state", "crdt", "multi", "shared"]},
        {"url": f"{BASE}/articles/full-benchmark-dump.html", "title": "Full benchmark dump: agent memory stores (6 MB)", "snippet": "Raw benchmark tables comparing agent state storage approaches.", "keywords": ["agent", "state", "storage", "benchmark", "comparison", "memory"]},
        {"url": f"{BASE}/articles/slow-mirror.html", "title": "Checkpointing agents (slow mirror)", "snippet": "Checkpoint and resume strategies for LLM agents.", "keywords": ["agent", "checkpoint", "resume", "state"]},
    ]
    results += specials
    (HERE / "search").mkdir(exist_ok=True)
    (HERE / "search" / "corpus.json").write_text(json.dumps(
        {"description": "Fixed search index for offline load tests (fixtures/web_server.py must run on 127.0.0.1:8765)",
         "results": results}, indent=1), encoding="utf-8")
    print(f"{len(pages)} articles, {len(results)} search entries ({len(specials)} special)")


if __name__ == "__main__":
    main()
