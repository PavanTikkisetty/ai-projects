"""Dependency-free HTTP server for portfolio-tracker-pro."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .core import APP_NAME, TAGLINE, TARGET_AUDIENCE, FEATURES, health, build_recommendation


def render_home() -> str:
    feature_items = "".join(f"<li>{feature}</li>" for feature in FEATURES)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{APP_NAME}</title>
  <style>
    body { font-family: Inter, system-ui, sans-serif; margin: 0; background: #0f172a; color: #e2e8f0; }
    main { max-width: 980px; margin: auto; padding: 56px 22px; }
    .hero { background: linear-gradient(135deg, #2563eb, #7c3aed); padding: 42px; border-radius: 26px; box-shadow: 0 24px 80px #02061788; }
    h1 { font-size: clamp(2.2rem, 6vw, 4.5rem); margin: 0 0 12px; }
    p, li { font-size: 1.08rem; line-height: 1.65; }
    .card { background: #111827; border: 1px solid #334155; border-radius: 18px; padding: 24px; margin-top: 22px; }
    code { color: #93c5fd; }
    a { color: #bfdbfe; }
  </style>
</head>
<body>
  <main>
    <section class="hero">
      <h1>{APP_NAME}</h1>
      <p>{TAGLINE}</p>
      <p><strong>Target:</strong> {TARGET_AUDIENCE}</p>
      <p><a href="/health">Health JSON</a> · <a href="/recommend?input=demo">Recommendation JSON</a></p>
    </section>
    <section class="card">
      <h2>Features</h2>
      <ul>{feature_items}</ul>
    </section>
    <section class="card">
      <h2>Run locally</h2>
      <p><code>python3 -m app.server --port 8000</code></p>
    </section>
  </main>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, body: bytes, content_type: str = "text/html; charset=utf-8", status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - stdlib API
        parsed = urlparse(self.path)
        if parsed.path == "/":
            self._send(render_home().encode("utf-8"))
        elif parsed.path == "/health":
            self._send(json.dumps(health()).encode("utf-8"), "application/json")
        elif parsed.path == "/features":
            self._send(json.dumps({"features": FEATURES}).encode("utf-8"), "application/json")
        elif parsed.path == "/recommend":
            query = parse_qs(parsed.query)
            self._send(json.dumps(build_recommendation(query.get("input", [""])[0])).encode("utf-8"), "application/json")
        else:
            self._send(json.dumps({"error": "not_found", "path": parsed.path}).encode("utf-8"), "application/json", 404)


def run(host: str = "127.0.0.1", port: int = 8000) -> None:
    server = ThreadingHTTPServer((host, port), Handler)
    print(f"Serving {APP_NAME} on http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=TAGLINE)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    run(args.host, args.port)
