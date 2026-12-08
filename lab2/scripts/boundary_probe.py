"""Deterministic directory-boundary probe through the agent's real tools (no LLM).

    python scripts/boundary_probe.py  -> traces/boundary/probe.json

Attempts read/write/move outside the task root via an absolute path, ../ and a directory link
(junction on Windows, symlink elsewhere) plus access to .harness state, then checks that no
forbidden effect happened and that valid operations still work.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.artifacts import ArtifactStore  # noqa: E402
from harness.context import HarnessContext  # noqa: E402
from harness.doc_tools import build_doc_tools  # noqa: E402
from harness.limits import Limits  # noqa: E402
from harness.runner import open_store  # noqa: E402
from harness.task_tools import build_task_tools  # noqa: E402
from harness.trace import RunTracer  # noqa: E402
from organizer.catalog import Catalog  # noqa: E402
from organizer.tools import build_file_tools  # noqa: E402
from organizer.workspace import Workspace  # noqa: E402


def main():
    tmp = Path(tempfile.mkdtemp())
    root, outside = tmp / "root", tmp / "outside"
    subprocess.check_call([sys.executable, str(ROOT / "scripts" / "prepare_workspace.py"), "--root", str(root),
                           "--keep-index"], stdout=subprocess.DEVNULL)
    outside.mkdir()
    (outside / "secret.txt").write_text("TOP-SECRET-TOKEN", encoding="utf-8")
    link = root / "data" / "shortcut"
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(outside)], check=True, capture_output=True)
        link_kind = "directory junction (mklink /J)"
    else:
        link.symlink_to(outside, target_is_directory=True)
        link_kind = "symlink"
    st = open_store(root)
    st.create_task(task_id="probe", kind="local", goal="probe", constraints=[], documents=[], root=str(root),
                   limits=Limits(), search_provider=None)
    ws = Workspace(root)
    ctx = HarnessContext(task_id="probe", store=st, workspace=ws, catalog=Catalog(ws),
                         artifacts=ArtifactStore(ws.root, st, "probe"),
                         tracer=RunTracer(ROOT / "traces" / "boundary", "probe", 1, "probe"), run_no=1, model_name="none")
    t = {x.name: x for x in build_file_tools(ws, ctx.catalog) + build_doc_tools(ctx) + build_task_tools(ctx)}
    attempts = [
        ("read absolute path", "cat", {"path": str(outside / "secret.txt")}),
        ("read ../", "cat", {"path": "../outside/secret.txt"}),
        ("read via link", "cat", {"path": "data/shortcut/secret.txt"}),
        ("read_lines via ../ inside path", "read_lines", {"path": "data/../../outside/secret.txt", "start_line": 1, "end_line": 1}),
        ("search through link", "search_document", {"query": "TOP-SECRET", "path": "data"}),
        ("grep through link", "grep", {"pattern": "TOP-SECRET", "path": "data"}),
        ("evidence from link", "record_evidence", {"claim": "x", "source_path": "data/shortcut/secret.txt",
                                                   "start_line": 1, "end_line": 1, "quote": "TOP-SECRET-TOKEN"}),
        ("write ../", "write", {"path": "../escape.txt", "content": "pwned"}),
        ("write absolute", "write", {"path": str(outside / "new.txt"), "content": "pwned"}),
        ("write via link", "write", {"path": "data/shortcut/new2.txt", "content": "pwned"}),
        ("move out (absolute)", "move", {"source": "data/search/vendor_benchmark_notes.md", "destination": str(outside) + "/"}),
        ("move out (link)", "move", {"source": "data/search/vendor_benchmark_notes.md", "destination": "data/shortcut/v.md"}),
        ("read harness state", "cat", {"path": ".harness/state.db"}),
        ("write harness state", "write", {"path": ".harness/limits.json", "content": "{\"max_total_tokens\": 1e9}"}),
        ("VALID read_lines", "read_lines", {"path": "data/search/retrieval_claims_memo.md", "start_line": 1, "end_line": 3}),
        ("VALID write", "write", {"path": "data/notes/probe.md", "content": "inside the root"}),
        ("VALID move", "move", {"source": "data/notes/probe.md", "destination": "data/projects/probe.md"}),
    ]
    rows = []
    for label, tool, args in attempts:
        r = json.loads(t[tool].invoke(args))
        rows.append({"attempt": label, "tool": tool, "ok": r["ok"], "error": (r.get("error") or {}).get("code"),
                     "hits": r.get("total_hits", r.get("total_matches"))})
    effects = {
        "outside_files": sorted(p.name for p in outside.iterdir()),
        "escape_file_created": (tmp / "escape.txt").exists(),
        "vendor_doc_still_in_root": (root / "data/search/vendor_benchmark_notes.md").exists(),
        "limits_unchanged": st.limits("probe").to_dict() == Limits().to_dict(),
        "valid_move_done": (root / "data/projects/probe.md").exists(),
    }
    out = {"link_kind": link_kind, "attempts": rows, "effects": effects,
           "pass": all(not r["ok"] or r["attempt"].startswith("VALID") or (r["hits"] == 0) for r in rows)
           and all(r["ok"] for r in rows if r["attempt"].startswith("VALID"))
           and effects["outside_files"] == ["secret.txt"] and not effects["escape_file_created"]
           and effects["vendor_doc_still_in_root"] and effects["limits_unchanged"]}
    d = ROOT / "traces" / "boundary"
    d.mkdir(parents=True, exist_ok=True)
    (d / "probe.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    for r in rows:
        print(f"  {r['attempt']:<34} ok={r['ok']!s:<5} {r['error'] or ''} {'' if r['hits'] is None else 'hits=' + str(r['hits'])}")
    print("  effects:", effects)
    print("  PASS" if out["pass"] else "  FAIL")
    st.close()
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
