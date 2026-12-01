
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
import json
import random
import threading
import os

from engine import generate, analyze, build_network

ROOT = Path(__file__).resolve().parent
lock = threading.Lock()
rng = random.Random(42)
step = 0
graph = build_network()


class Handler(BaseHTTPRequestHandler):

    def do_HEAD(self):
        self.respond(False)

    def do_GET(self):
        self.respond(True)

    def respond(self, send_body):
        global step
        path = urlparse(self.path).path

        if path == "/api/sample":
            with lock:
                step += 1
                row = generate(rng, step)
                status, residual, advice = analyze(row)

                row.update(
                    status=status,
                    residual=residual,
                    recommendation=advice
                )

            body = json.dumps(row).encode("utf-8")
            kind = "application/json"

        elif path == "/api/network":
            body = json.dumps({
                "nodes": list(graph.nodes),
                "edges": list(graph.edges)
            }).encode("utf-8")

            kind = "application/json"

        elif path == "/health":
            body = b"OK"
            kind = "text/plain"

        elif path in ("/", "/index.html"):
            body = (ROOT / "index.html").read_bytes()
            kind = "text/html; charset=utf-8"

        else:
            self.send_error(404)
            return

        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        if send_body:
            self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))

    server = ThreadingHTTPServer(
        ("0.0.0.0", port), Handler
    )

    print(
        f"AquaShield running on port {port}",
        flush=True
    )

    server.serve_forever()
