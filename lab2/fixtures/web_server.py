"""Local HTTP fixture server for Scenario B load tests (127.0.0.1:8765).

    python fixtures/web_server.py [--port 8765] [--log traces/fixture_http_log.jsonl]

Special paths: /old/durable-execution (301 redirect), /loop/a <-> /loop/b (redirect loop),
/articles/agent-state-in-the-cloud.html (503 always), /articles/removed-post.html (404),
/articles/flaky-crdt-notes.html (503 twice, then 200), /articles/full-benchmark-dump.html
(6 MB body), /articles/slow-mirror.html (responds after 40 s). Every request is logged, so
cache hits can be shown to cause no network request.
"""
from __future__ import annotations

import argparse
import json
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SITE = Path(__file__).resolve().parent / "web" / "site"
FLAKY = {"n": 0}
LOCK = threading.Lock()


class Handler(BaseHTTPRequestHandler):
    log_path: Path | None = None

    def log_message(self, *a):  # quiet
        pass

    def _log(self, status, size):
        if self.log_path:
            with LOCK, open(self.log_path, "a", encoding="utf-8") as fh:
                fh.write(json.dumps({"ts": datetime.now(timezone.utc).isoformat(), "path": self.path,
                                     "status": status, "bytes": size}) + "\n")

    def _send(self, status, body=b"", ctype="text/html; charset=utf-8", headers=None):
        try:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if body:
                self.wfile.write(body)
        except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
            pass

    def do_GET(self):
        self._log("received", 0)   # logged on receipt, so slow/abandoned requests are counted too
        path = self.path.split("?", 1)[0].split("#", 1)[0]
        if path == "/old/durable-execution":
            return self._send(301, headers={"Location": "/articles/durable-execution-overview.html"})
        if path == "/loop/a":
            return self._send(302, headers={"Location": "/loop/b"})
        if path == "/loop/b":
            return self._send(302, headers={"Location": "/loop/a"})
        if path == "/articles/agent-state-in-the-cloud.html":
            return self._send(503, b"<h1>Service Unavailable</h1>")
        if path == "/articles/flaky-crdt-notes.html":
            with LOCK:
                FLAKY["n"] += 1
                n = FLAKY["n"]
            if n <= 2:
                return self._send(503, b"<h1>Temporarily unavailable</h1>")
            path = "/articles/crdt-shared-state-overview.html"
        if path == "/articles/full-benchmark-dump.html":
            row = "<tr><td>run</td><td>sqlite-checkpoints</td><td>resume 97%</td><td>42k tokens</td></tr>\n"
            body = ("<html><head><title>Full benchmark dump</title></head><body><h1>Benchmark dump</h1>"
                    "<p>Key result: task ledgers plus SQLite checkpoints resumed 97 percent of interrupted runs.</p><table>"
                    + row * (6_000_000 // len(row)) + "</table></body></html>").encode()
            return self._send(200, body)
        if path == "/articles/slow-mirror.html":
            time.sleep(40)
            return self._send(200, b"<html><body>late</body></html>")
        f = (SITE / path.lstrip("/")).resolve()
        if f.is_file() and f.is_relative_to(SITE):
            return self._send(200, f.read_bytes())
        if path == "/":
            return self._send(200, b"<html><head><title>Fixture site</title></head><body>Fixture site</body></html>")
        return self._send(404, b"<h1>Not Found</h1>")


def serve_in_thread(port: int = 0, log: Path | None = None):
    """Start the fixture server in a daemon thread (tests). Returns (server, base_url)."""
    Handler.log_path = log
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--log")
    a = ap.parse_args()
    if a.log:
        Handler.log_path = Path(a.log)
        Handler.log_path.parent.mkdir(parents=True, exist_ok=True)
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    print(f"fixture server on http://127.0.0.1:{a.port}", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
