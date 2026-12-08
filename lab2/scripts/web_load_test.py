"""Deterministic web load test through the real harness web tools (no LLM).

    python scripts/web_load_test.py      -> traces/web-load/load_test.json (+ .md)

Uses a temporary task root and the fixture server on a free port (own request log), so the
harness counters can be reconciled with what the server actually received.
"""
from __future__ import annotations

import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "fixtures"))

from web_server import serve_in_thread  # noqa: E402

from harness.artifacts import ArtifactStore  # noqa: E402
from harness.context import HarnessContext  # noqa: E402
from harness.limits import load_limits  # noqa: E402
from harness.research_tools import build_research_tools  # noqa: E402
from harness.runner import open_store  # noqa: E402
from harness.trace import RunTracer  # noqa: E402
from organizer.catalog import Catalog  # noqa: E402
from organizer.workspace import Workspace  # noqa: E402

OUT = ROOT / "traces" / "web-load"


def ctx_for(root, tid):
    st = open_store(root)
    ws = Workspace(root)
    return HarnessContext(task_id=tid, store=st, workspace=ws, catalog=Catalog(ws),
                          artifacts=ArtifactStore(ws.root, st, tid), tracer=RunTracer(OUT, tid, 1, "load"),
                          run_no=1, model_name="none")


async def call(tool, **args):
    return json.loads(await tool.ainvoke(args))


async def scenario(root, tid, limits, log, fetch_all=True):
    st = open_store(root)
    st.create_task(task_id=tid, kind="web", goal="load test", constraints=[], documents=[], root=str(root),
                   limits=load_limits(None, limits), search_provider="fixture")
    ctx = ctx_for(root, tid)
    t = {x.name: x for x in build_research_tools(ctx, ROOT / "fixtures")}
    steps = []
    plan = [("agent state storage memory", p) for p in range(1, 7)] +         [(q, 1) for q in ["checkpoint resume durable execution", "vector memory limitations",
                          "event sourcing agent runs", "crdt shared state benchmark"]]
    for q, page in plan:
        if True:
            r = await call(t["web_search"], query=q, page=page, max_results=10)
            steps.append({"op": "search", "query": q, "page": page, "ok": r["ok"],
                          "new": r.get("new_urls"), "error": (r.get("error") or {}).get("code")})
    r = await call(t["web_search"], query="agent state storage memory", page=1, max_results=10)
    steps.append({"op": "search-repeat", "cached": r.get("cached")})
    urls = st.q("SELECT url_id, url FROM urls WHERE task_id=? ORDER BY url_id", tid)
    if fetch_all:
        for u in urls:
            r = await call(t["web_fetch"], url_or_id=u["url_id"])
            steps.append({"op": "fetch", "url": u["url"].split("8765")[-1] if "8765" in u["url"] else u["url"][-60:],
                          "ok": r["ok"], "requests": r.get("network_requests", (r.get("error") or {}).get("http_requests_made")),
                          "redirects": r.get("redirects"), "retries": r.get("retries", (r.get("error") or {}).get("retries")),
                          "truncated": r.get("truncated_body"), "error": (r.get("error") or {}).get("code")})
        for u in urls[:5]:
            r = await call(t["web_fetch"], url_or_id=u["url_id"])
            steps.append({"op": "refetch", "url_id": u["url_id"], "cached": r.get("cached"),
                          "error": (r.get("error") or {}).get("code")})
    usage = st.usage(tid)
    server = [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else []
    return {"task": tid, "limits": limits, "discovered_urls": len(urls), "queue": st.queue_counts(tid),
            "queries": len(st.q("SELECT id FROM queries WHERE task_id=?", tid)), "usage": usage,
            "server_requests_logged": len(server), "steps": steps}


async def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    root = tmp / "root"
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "prepare_workspace.py"), "--root", str(root),
                           "--keep-index"], stdout=subprocess.DEVNULL)
    results = {}
    for name, limits, fetch in [
        ("full", ["max_search_calls=12", "max_http_requests=200", "http_timeout_s=3", "backoff_base_s=0.2"], True),
        ("low-http-budget", ["max_search_calls=12", "max_http_requests=10", "http_timeout_s=3", "backoff_base_s=0.2"], True),
    ]:
        log = tmp / f"{name}.http.jsonl"
        srv, base = serve_in_thread(0, log)
        os.environ["FIXTURE_WEB_BASE"] = base
        results[name] = await scenario(root, f"load-{name}", limits, log, fetch)
        srv.shutdown()
    (OUT / "load_test.json").write_text(json.dumps(results, indent=1), encoding="utf-8")
    lines = ["# Web load test (fixture search + fixture HTTP server, no LLM)", ""]
    for name, r in results.items():
        u = r["usage"]
        lines += [f"## {name}", "", f"- limits: {r['limits']}",
                  f"- queries issued: {r['queries']} (search calls charged {u['search_calls']}, cache hits {u['search_cache_hits']})",
                  f"- discovered unique URLs: {r['discovered_urls']}; queue: {r['queue']}",
                  f"- HTTP requests charged {u['http_requests']} = server log {r['server_requests_logged']}; "
                  f"retries {u['http_retries']}, redirects {u['http_redirects']}, bytes {u['download_bytes']}, "
                  f"fetch cache hits {u['fetch_cache_hits']}", "",
                  "| op | target | ok/cached | requests | redirects | retries | truncated | error |",
                  "|---|---|---|---|---|---|---|---|"]
        for s in r["steps"]:
            if s["op"] in ("fetch", "refetch"):
                lines.append(f"| {s['op']} | {s.get('url', s.get('url_id'))} | {s.get('ok', s.get('cached'))} | "
                             f"{s.get('requests', '')} | {s.get('redirects', '')} | {s.get('retries', '')} | "
                             f"{s.get('truncated', '')} | {s.get('error') or ''} |")
        lines.append("")
    (OUT / "load_test.md").write_text("\n".join(lines), encoding="utf-8")
    for name, r in results.items():
        u = r["usage"]
        print(name, "urls", r["discovered_urls"], "queue", r["queue"], "http", u["http_requests"],
              "server", r["server_requests_logged"], "cache", u["fetch_cache_hits"], "search", u["search_calls"])
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    asyncio.run(main())
