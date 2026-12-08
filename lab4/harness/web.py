"""Web search providers, URL normalization, accounted HTTP fetching and HTML text extraction."""
from __future__ import annotations

import asyncio
import json
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import parse_qs, parse_qsl, unquote, urlencode, urljoin, urlsplit, urlunsplit

import httpx
from bs4 import BeautifulSoup

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) lab2-research-harness/1.0"
TRACKING_PARAMS = re.compile(r"^(utm_.*|ref|ref_src|fbclid|gclid|mc_cid|mc_eid|source)$", re.I)


# URLs
def normalize_url(url: str) -> str:
    """Canonical form used for queue de-duplication (not for fetching)."""
    parts = urlsplit(url.strip())
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    port = parts.port
    if port and not ((scheme == "http" and port == 80) or (scheme == "https" and port == 443)):
        host = f"{host}:{port}"
    path = re.sub(r"/{2,}", "/", parts.path or "/")
    if len(path) > 1 and path.endswith("/"):
        path = path[:-1]
    query = urlencode(sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
                             if not TRACKING_PARAMS.match(k)))
    return urlunsplit((scheme, host, path, query, ""))


def norm_query(q: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", q.lower()))


# search providers
@dataclass
class SearchResult:
    url: str
    title: str
    snippet: str


class SearchError(Exception):
    pass


class FixtureSearch:
    """Deterministic offline search over fixtures/search/corpus.json (>= 50 URLs) for load tests.
    Ranking: term overlap with title/snippet/keywords; ties broken by corpus order."""
    name = "fixture"

    def __init__(self, corpus_path: Path, base_url: str | None = None):
        self.entries = json.loads(Path(corpus_path).read_text(encoding="utf-8"))["results"]
        if base_url:  # tests serve the fixture site on another port
            for e in self.entries:
                e["url"] = re.sub(r"^(?i:http)://127\.0\.0\.1:8765", base_url.rstrip("/"), e["url"])

    async def search(self, query: str, page: int, n: int) -> list[SearchResult]:
        terms = set(norm_query(query).split())
        stop = {"the", "a", "an", "of", "for", "and", "or", "in", "to", "on", "with", "llm", "vs"}
        terms -= stop
        scored = []
        for i, e in enumerate(self.entries):
            hay = set(norm_query(" ".join([e["title"], e["snippet"], " ".join(e.get("keywords", []))])).split())
            s = len(terms & hay)
            if s:
                scored.append((-s, i, e))
        scored.sort()
        sel = scored[(page - 1) * n: page * n]
        return [SearchResult(e["url"], e["title"], e["snippet"]) for _, _, e in sel]


class DuckDuckGoSearch:
    """Real web search through DuckDuckGo's HTML endpoint (no API key)."""
    name = "duckduckgo"

    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout

    async def search(self, query: str, page: int, n: int) -> list[SearchResult]:
        data = {"q": query, "kl": "wt-wt"}
        if page > 1:
            data.update({"s": str((page - 1) * 10), "dc": str((page - 1) * 10 + 1)})
        async with httpx.AsyncClient(timeout=self.timeout, headers={"User-Agent": USER_AGENT}) as c:
            r = await c.post("https://html.duckduckgo.com/html/", data=data)
        if r.status_code != 200:
            raise SearchError(f"duckduckgo HTTP {r.status_code}")
        soup = BeautifulSoup(r.text, "html.parser")
        out = []
        for res in soup.select("div.result"):
            if "result--ad" in (res.get("class") or []):
                continue
            a = res.select_one("a.result__a")
            if not a or not a.get("href"):
                continue
            href = a["href"]
            if "duckduckgo.com/l/?" in href:
                href = unquote(parse_qs(urlsplit(href).query).get("uddg", [href])[0])
            if href.startswith("//"):
                href = "https:" + href
            if not href.startswith("http") or "duckduckgo.com/y.js" in href:
                continue
            sn = res.select_one(".result__snippet")
            out.append(SearchResult(href, a.get_text(" ", strip=True), sn.get_text(" ", strip=True) if sn else ""))
        if not out and "anomaly" in r.text.lower():
            raise SearchError("duckduckgo returned an anti-bot page")
        return out[:n]


class WikipediaSearch:
    name = "wikipedia"

    def __init__(self, timeout: float = 15.0):
        self.timeout = timeout

    async def search(self, query: str, page: int, n: int) -> list[SearchResult]:
        params = {"action": "query", "list": "search", "srsearch": query, "format": "json",
                  "srlimit": n, "sroffset": (page - 1) * n}
        async with httpx.AsyncClient(timeout=self.timeout, headers={"User-Agent": USER_AGENT}) as c:
            r = await c.get("https://en.wikipedia.org/w/api.php", params=params)
        if r.status_code != 200:
            raise SearchError(f"wikipedia HTTP {r.status_code}")
        out = []
        for hit in r.json().get("query", {}).get("search", []):
            title = hit["title"]
            snippet = BeautifulSoup(hit.get("snippet", ""), "html.parser").get_text()
            out.append(SearchResult("https://en.wikipedia.org/wiki/" + title.replace(" ", "_"), title, snippet))
        return out


class LangSearchSearch:
    """Real web search through the LangSearch Web Search API (key: LANGSEARCH_API_KEY in .env).
    The API has no page parameter, so page p requests p*n results and returns the last n."""
    name = "langsearch"
    URL = "https://api.langsearch.com/v1/web-search"

    def __init__(self, api_key: str, timeout: float = 30.0):
        self.api_key = api_key
        self.timeout = timeout
        self.last_usage: dict | None = None

    async def search(self, query: str, page: int, n: int) -> list[SearchResult]:
        count = min(n * page, 10)
        if (page - 1) * n >= count:
            return []
        body = {"query": query, "count": count, "freshness": "noLimit", "summary": False}
        async with httpx.AsyncClient(timeout=self.timeout) as c:
            r = await c.post(self.URL, json=body, headers={"Authorization": f"Bearer {self.api_key}"})
        if r.status_code != 200:
            raise SearchError(f"langsearch HTTP {r.status_code}: {r.text[:120]}")
        d = r.json()
        if d.get("code") not in (200, None):
            raise SearchError(f"langsearch code {d.get('code')}: {d.get('msg')}")
        self.last_usage = d.get("usage")
        vals = ((d.get("data") or {}).get("webPages") or {}).get("value") or []
        out = [SearchResult(v["url"], v.get("name") or v["url"], re.sub(r"\s+", " ", v.get("snippet") or "")[:300])
               for v in vals if v.get("url", "").startswith("http")]
        return out[(page - 1) * n: page * n]


class FallbackSearch:
    """LangSearch first (if a key is configured), then DuckDuckGo, then Wikipedia when the
    previous provider fails or returns nothing. Each provider attempt is one search call."""
    name = "auto"

    def __init__(self, timeout: float = 15.0):
        key = os.environ.get("LANGSEARCH_API_KEY", "").strip()
        self.providers = ([LangSearchSearch(key, max(timeout, 30.0))] if key else []) + \
            [DuckDuckGoSearch(timeout), WikipediaSearch(timeout)]
        self.last_used = None

    async def search(self, query, page, n):
        errors = []
        for p in self.providers:
            try:
                res = await p.search(query, page, n)
                if res:
                    self.last_used = p.name
                    return res
            except (SearchError, httpx.HTTPError) as e:
                errors.append(f"{p.name}: {e}")
        if errors:
            raise SearchError("; ".join(errors))
        return []


def make_provider(name: str, fixtures_dir: Path, timeout: float):
    if name == "fixture":
        return FixtureSearch(fixtures_dir / "search" / "corpus.json", os.environ.get("FIXTURE_WEB_BASE"))
    if name == "langsearch":
        key = os.environ.get("LANGSEARCH_API_KEY", "").strip()
        if not key:
            raise SearchError("LANGSEARCH_API_KEY is not set (.env)")
        return LangSearchSearch(key, max(timeout, 30.0))
    if name == "duckduckgo":
        return DuckDuckGoSearch(timeout)
    if name == "wikipedia":
        return WikipediaSearch(timeout)
    return FallbackSearch(timeout)


# accounted fetching
@dataclass
class FetchOutcome:
    ok: bool
    url: str
    final_url: str | None = None
    status: int | None = None
    content_type: str = ""
    body: bytes = b""
    truncated: bool = False
    requests: int = 0
    retries: int = 0
    redirects: int = 0
    chain: list = field(default_factory=list)
    error_code: str | None = None
    error: str | None = None


class BudgetDenied(Exception):
    pass


async def accounted_fetch(url: str, *, consume_request, add_bytes, remaining_bytes, limits,
                          client: httpx.AsyncClient | None = None) -> FetchOutcome:
    """GET with manual redirects and retries. Every HTTP request (first try, retry, redirect hop)
    first calls consume_request(); if it returns False the fetch stops with BUDGET_EXHAUSTED.
    Bodies are streamed and cut at min(max_page_bytes, remaining download budget)."""
    out = FetchOutcome(ok=False, url=url)
    current = url
    own = client is None
    client = client or httpx.AsyncClient(follow_redirects=False, headers={"User-Agent": USER_AGENT})
    try:
        while True:
            redirect_to = None
            for attempt in range(limits.max_retries + 1):
                if not consume_request(retry=attempt > 0):
                    out.error_code, out.error = "BUDGET_EXHAUSTED", "HTTP request budget exhausted before request"
                    return out
                out.requests += 1
                if attempt:
                    out.retries += 1
                cap = min(limits.max_page_bytes, remaining_bytes())
                if cap <= 0:
                    out.error_code, out.error = "BUDGET_EXHAUSTED", "download byte budget exhausted"
                    return out
                try:
                    async with client.stream("GET", current, timeout=httpx.Timeout(limits.http_timeout_s)) as r:
                        out.chain.append({"url": current, "status": r.status_code, "attempt": attempt + 1})
                        if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("location"):
                            redirect_to = urljoin(current, r.headers["location"])
                            break
                        if r.status_code in (429, 500, 502, 503, 504):
                            out.status, out.error_code = r.status_code, "HTTP_ERROR"
                            out.error = f"HTTP {r.status_code} (retryable)"
                            if attempt < limits.max_retries:
                                await asyncio.sleep(limits.backoff_base_s * (2 ** attempt))
                                continue
                            out.error = f"HTTP {r.status_code}; retries exhausted after {attempt + 1} attempts"
                            return out
                        buf = bytearray()
                        async for chunk in r.aiter_bytes():
                            buf.extend(chunk)
                            if len(buf) >= cap:
                                out.truncated = True
                                del buf[cap:]
                                break
                        add_bytes(len(buf))
                        out.status, out.final_url = r.status_code, current
                        out.content_type = r.headers.get("content-type", "")
                        out.body = bytes(buf)
                        if r.status_code >= 400:
                            out.error_code, out.error = "HTTP_ERROR", f"HTTP {r.status_code}"
                            return out
                        out.ok, out.error_code, out.error = True, None, None
                        return out
                except (httpx.TimeoutException, httpx.TransportError) as e:
                    kind = "TIMEOUT" if isinstance(e, httpx.TimeoutException) else "NETWORK_ERROR"
                    out.chain.append({"url": current, "error": kind, "attempt": attempt + 1})
                    out.error_code, out.error = kind, f"{type(e).__name__}: {str(e)[:160]}"
                    if attempt < limits.max_retries:
                        await asyncio.sleep(limits.backoff_base_s * (2 ** attempt))
                        continue
                    out.error += f"; retries exhausted after {attempt + 1} attempts"
                    return out
            if redirect_to is None:
                return out
            out.redirects += 1
            if out.redirects > limits.max_redirects:
                out.error_code, out.error = "TOO_MANY_REDIRECTS", f"more than {limits.max_redirects} redirects"
                return out
            current = redirect_to
    finally:
        if own:
            await client.aclose()


# HTML -> text
def html_to_text(html: str, base_url: str, max_links: int) -> tuple[str, str, list[dict]]:
    soup = BeautifulSoup(html, "html.parser")
    title = (soup.title.get_text(" ", strip=True) if soup.title else "") or base_url
    links, seen = [], set()
    for a in soup.find_all("a", href=True):
        href = urljoin(base_url, a["href"])
        if not href.startswith(("http://", "https://")):
            continue
        n = normalize_url(href)
        if n in seen or n == normalize_url(base_url):
            continue
        seen.add(n)
        text = a.get_text(" ", strip=True)[:80]
        if text:
            links.append({"url": href, "text": text})
    for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "form", "iframe"]):
        tag.decompose()
    for level in range(1, 5):
        for h in soup.find_all(f"h{level}"):
            h.insert_before("\n" + "#" * level + " ")
            h.insert_after("\n")
    for blk in soup.find_all(["p", "li", "pre", "blockquote", "tr", "div", "br"]):
        blk.insert_after("\n")
    raw = soup.get_text("")
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in raw.splitlines()]
    out, blank = [], 0
    for ln in lines:
        if not ln:
            blank += 1
            if blank == 1:
                out.append("")
            continue
        blank = 0
        out.append(ln)
    return title, "\n".join(out).strip(), links[:max_links]
