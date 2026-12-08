"""Calibrate the character-based token estimate against the provider's reported prompt_tokens.

    python scripts/calibrate_tokens.py     -> prints a table and writes traces/token_calibration.json

Sends small requests (max_tokens=1) with representative content: handbook prose, a JSON tool
result, the harness system prompt + tool schemas, web page text. Cost: a few thousand tokens.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from organizer.config import load_settings  # noqa: E402
from harness.tokens import CHARS_PER_TOKEN, estimate_text  # noqa: E402


def main():
    s = load_settings()
    hb = (ROOT / "fixtures" / "corpus" / "search_systems_handbook.md").read_text(encoding="utf-8")
    web = (ROOT / "fixtures" / "web" / "site" / "articles").glob("*.html")
    from harness.web import html_to_text
    web_text = "\n".join(html_to_text(p.read_text(encoding="utf-8"), "http://x/", 5)[1] for p in list(web)[:4])
    tool_json = json.dumps({"ok": True, "tool": "read_pages", "text": hb[20000:26000],
                            "pages": [12, 13], "lines": [200, 260]}, ensure_ascii=False)
    samples = {"handbook_prose": hb[:12000], "tool_result_json": tool_json, "web_page_text": web_text[:12000],
               "mixed_symbols": json.dumps([{"url_id": f"u-{i:08x}", "status": "done", "score": i / 7}
                                            for i in range(150)])}
    rows = []
    with httpx.Client(timeout=120) as c:
        base = None
        for name, text in [("empty", "x")] + list(samples.items()):
            r = c.post(s.llm_base_url + "/chat/completions",
                       headers={"Authorization": f"Bearer {s.llm_api_key}"},
                       json={"model": s.llm_model, "max_tokens": 1, "messages": [{"role": "user", "content": text}]})
            r.raise_for_status()
            pt = r.json()["usage"]["prompt_tokens"]
            if base is None:
                base = pt - 1
                continue
            content_tokens = pt - base
            rows.append({"sample": name, "chars": len(text), "provider_tokens": content_tokens,
                         "estimate": estimate_text(text), "chars_per_token": round(len(text) / content_tokens, 2),
                         "estimate_over_actual": round(estimate_text(text) / content_tokens, 3)})
    out = {"model": s.llm_model, "CHARS_PER_TOKEN": CHARS_PER_TOKEN, "template_overhead_tokens": base, "rows": rows}
    (ROOT / "traces").mkdir(exist_ok=True)
    (ROOT / "traces" / "token_calibration.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
