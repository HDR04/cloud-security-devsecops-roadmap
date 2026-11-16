"""Tiny web app for Week 2 — Docker and container security.

Standard library only: no pip install, so the secure image stays small
and the lab focuses on the Dockerfile, not on dependencies.
Run locally (no Docker needed):  python app.py  -> http://localhost:8000/
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            self._send(200, {"status": "ok"})
        elif self.path == "/":
            self._send(200, {
                "message": "Hello from docker-secure-app (Week 2)",
                "uid": os.getuid(),
                "user": os.environ.get("USER", "unknown"),
            })
        else:
            self._send(404, {"error": "not found"})

    def log_message(self, *args):  # keep the terminal readable
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Listening on http://localhost:{port} (uid={os.getuid()})")
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
