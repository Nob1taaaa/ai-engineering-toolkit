"""Generate replay evidence and serve the actual offline runner on loopback.

python demo.py --export replay.html    # executable fixture snapshot
python demo.py --serve                  # live UI / API, regenerates evidence in memory
"""
from __future__ import annotations

import argparse
import asyncio
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit

from agentlab import SCENARIOS, scenario, summarize
from test_agentlab import EXPECTED

HERE = Path(__file__).resolve().parent
TEMPLATE_TOKEN = "__LAB_RECORDS_JSON__"
MODE_TOKEN = 'data-mode="replay"'

FIELDS = (
    ("status", "Agent completion"),
    ("attempts", "Handler attempts"),
    ("effects", "Committed effects"),
    ("cancelled", "Cancellations observed"),
    ("last_tool_error", "Final tool error"),
)


async def capture(name: str) -> dict:
    if name not in SCENARIOS:
        raise ValueError("unknown scenario")
    record = summarize(name, await scenario(name))
    checks = [
        {"key": key, "label": label, "expected": expected,
         "observed": record[key], "passed": record[key] == expected}
        for (key, label), expected in zip(FIELDS, EXPECTED[name])
    ]
    expected_stock = 10 - 2 * record["effects"]
    checks.append({"key": "inventory", "label": "Inventory consistency",
                   "expected": expected_stock, "observed": record["stock"],
                   "passed": record["stock"] == expected_stock})
    return {"record": record, "checks": checks,
            "passed": all(check["passed"] for check in checks)}


async def capture_all() -> dict:
    return {name: await capture(name) for name in SCENARIOS}


def render_page(template: str, captures: dict, live: bool = False) -> str:
    if template.count(TEMPLATE_TOKEN) != 1 or template.count(MODE_TOKEN) != 1:
        raise ValueError("invalid replay template")
    # Escape HTML-delimiting chars before embedding JSON in a script data block.
    payload = json.dumps(captures, ensure_ascii=True, separators=(",", ":"))
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    html = template.replace(TEMPLATE_TOKEN, payload)
    return html.replace(MODE_TOKEN, 'data-mode="live"') if live else html


def template_text() -> str:
    return (HERE / "demo_template.html").read_text(encoding="utf-8")


def build_replay(template: str | None = None) -> str:
    captures = asyncio.run(capture_all())
    if not all(item["passed"] for item in captures.values()):
        raise RuntimeError("fixture invariant failed; refusing to export")
    return render_page(template if template is not None else template_text(), captures)


def handler_for(html: str):
    page = html.encode("utf-8")

    class DemoHandler(BaseHTTPRequestHandler):
        # Local demo only; avoid logging query strings or any raw input.
        def log_message(self, *args):
            pass

        def respond(self, status: int, content: bytes, mime: str):
            self.send_response(status)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy",
                             "default-src 'none'; script-src 'unsafe-inline'; "
                             "style-src 'unsafe-inline'; connect-src 'self'; "
                             "img-src 'self' data:; base-uri 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(content)

        def send_json(self, status: int, payload: dict):
            self.respond(status, json.dumps(payload, separators=(",", ":")).encode(),
                         "application/json; charset=utf-8")

        def do_GET(self):
            # Prevent access via a non-loopback Host (including DNS rebinding).
            host = self.headers.get("Host", "").lower().split(":")[0]
            if host not in {"127.0.0.1", "localhost"}:
                self.send_json(403, {"error": "loopback_host_required"})
                return
            try:
                parsed = urlsplit(self.path)
            except ValueError:
                self.send_json(400, {"error": "invalid_path"})
                return
            if parsed.query or parsed.fragment or parsed.netloc:
                self.send_json(400, {"error": "unexpected_url_component"})
                return
            if parsed.path == "/":
                self.respond(200, page, "text/html; charset=utf-8")
                return
            if parsed.path.startswith("/api/scenario/"):
                name = parsed.path.removeprefix("/api/scenario/")
                if name not in SCENARIOS:
                    self.send_json(404, {"error": "unknown_scenario"})
                    return
                try:
                    self.send_json(200, asyncio.run(capture(name)))
                except (RuntimeError, ValueError):
                    self.send_json(500, {"error": "fixture_failed"})
                return
            self.send_json(404, {"error": "not_found"})

    return DemoHandler


def make_server(port: int = 8765, template: str | None = None) -> HTTPServer:
    captures = asyncio.run(capture_all())
    html = render_page(template if template is not None else template_text(),
                       captures, live=True)
    return HTTPServer(("127.0.0.1", port), handler_for(html))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--export", type=Path, metavar="FILE", help="write a standalone replay HTML")
    mode.add_argument("--serve", action="store_true", help="start loopback-only demo")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.export:
        args.export.write_text(build_replay(), encoding="utf-8")
        print("Exported offline replay:", args.export)
        return
    if not 0 <= args.port <= 65535:
        parser.error("port must be between 0 and 65535")
    with make_server(args.port) as server:
        print(f"Local lab: http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
