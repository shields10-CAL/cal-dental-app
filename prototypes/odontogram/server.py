"""Small, read-only static server for the fictional charting prototype."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import os

STATIC = Path(__file__).resolve().parent / "static"
ROUTES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/app.mjs": ("app.mjs", "text/javascript; charset=utf-8"),
    "/chart.mjs": ("chart.mjs", "text/javascript; charset=utf-8"),
    "/model.mjs": ("model.mjs", "text/javascript; charset=utf-8"),
}


class Handler(BaseHTTPRequestHandler):
    def serve(self, head_only=False):
        path = urlsplit(self.path).path
        if path == "/healthz":
            data, content_type = b"ok\n", "text/plain; charset=utf-8"
        elif path in ROUTES:
            filename, content_type = ROUTES[path]
            data = (STATIC / filename).read_bytes()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'self'; "
                         "img-src 'self'; connect-src 'none'; base-uri 'none'; "
                         "form-action 'none'; frame-ancestors 'none'")
        self.end_headers()
        if not head_only:
            self.wfile.write(data)

    def do_GET(self):
        self.serve()

    def do_HEAD(self):
        self.serve(head_only=True)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"Fictional dental chart prototype listening on port {port}", flush=True)
    with ThreadingHTTPServer(("0.0.0.0", port), Handler) as server:
        server.serve_forever()
