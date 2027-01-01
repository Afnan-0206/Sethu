"""Explicit synthetic origin for demo and failure tests. Always loopback."""

import hashlib
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Origin:
    def __init__(self, files: dict[str, bytes], delay: float = 0):
        self.mode = "normal"
        self.release_stall = threading.Event()
        self.delay = delay
        self.hits: list[tuple[str, str | None]] = []
        self.files = files
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_GET(self):
                data = files.get(self.path)
                mode = owner.mode
                requested = self.headers.get("Range")
                owner.hits.append((self.path, requested))
                if len(owner.hits) > 1000:
                    del owner.hits[:500]
                if data is None or mode == "down":
                    return self.send_error(503 if mode == "down" else 404)
                # A bounded unresponsive fixture; tests release it explicitly.
                if mode == "stall" and not owner.release_stall.wait(10):
                    return self.send_error(503)
                etag = '"' + hashlib.sha256(data).hexdigest() + '"'
                if mode == "changed":
                    etag = '"new"'
                resume = (
                    requested
                    and self.headers.get("If-Range") == etag
                    and mode != "ignore"
                )
                offset = int(requested[6:-1]) if resume else 0
                self.send_response(206 if resume else 200)
                if mode == "wrong-tag" and resume:
                    etag = '"another"'
                if resume:
                    first = 0 if mode == "bad-range" else offset
                    self.send_header(
                        "Content-Range", f"bytes {first}-{len(data) - 1}/{len(data)}"
                    )
                if mode not in ("no-tag", "cut-no-tag"):
                    self.send_header("ETag", etag)
                if mode != "no-length":
                    self.send_header(
                        "Content-Length",
                        str(len(data) - offset + int(mode == "bad-length")),
                    )
                self.end_headers()
                end = len(data) // 2 if mode in ("cut", "cut-no-tag") else len(data)
                try:
                    for start in range(offset, end, 8192):
                        self.wfile.write(data[start : min(end, start + 8192)])
                        if owner.delay:
                            time.sleep(owner.delay)
                except (BrokenPipeError, ConnectionResetError):
                    return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server.server_port}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def close(self):
        self.release_stall.set()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
