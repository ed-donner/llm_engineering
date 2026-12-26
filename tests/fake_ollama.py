"""A tiny stand-in for the Ollama HTTP server, used by the unit tests.

It records every request body and returns canned replies in Ollama's native
(/api/...) and OpenAI-compatible (/v1/...) formats.
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Self


class FakeOllama:
    def __init__(self) -> None:
        self.requests: list[tuple[str, dict]] = []
        handler = self._make_handler()
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self) -> Self:
        self.thread.start()
        return self

    def __exit__(self, *exc) -> None:
        self.server.shutdown()
        self.server.server_close()

    def last(self, path_prefix: str) -> dict:
        for path, body in reversed(self.requests):
            if path.startswith(path_prefix):
                return body
        raise AssertionError(
            f"no request to {path_prefix}; saw {[p for p, _ in self.requests]}"
        )

    def _make_handler(self):
        fake = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args) -> None:  # keep test output quiet
                pass

            def _send(self, payload: dict) -> None:
                data = json.dumps(payload).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self) -> None:
                fake.requests.append((self.path, {}))
                if self.path.startswith("/api/tags"):
                    self._send({"models": [{"name": "inkling-2-mini:latest"}]})
                else:
                    self._send({})

            def do_POST(self) -> None:
                length = int(self.headers.get("Content-Length", 0))
                body = json.loads(self.rfile.read(length) or b"{}")
                fake.requests.append((self.path, body))
                model = body.get("model", "")
                if self.path.startswith("/api/chat"):
                    self._send(
                        {
                            "model": model,
                            "created_at": "2026-12-04T00:00:00Z",
                            "message": {"role": "assistant", "content": "ok"},
                            "done": True,
                            "done_reason": "stop",
                            "prompt_eval_count": 3,
                            "eval_count": 1,
                        }
                    )
                elif self.path.startswith("/v1/chat/completions"):
                    self._send(
                        {
                            "id": "x",
                            "object": "chat.completion",
                            "created": 0,
                            "model": model,
                            "choices": [
                                {
                                    "index": 0,
                                    "finish_reason": "stop",
                                    "message": {"role": "assistant", "content": "ok"},
                                }
                            ],
                            "usage": {
                                "prompt_tokens": 3,
                                "completion_tokens": 1,
                                "total_tokens": 4,
                            },
                        }
                    )
                elif self.path.startswith("/v1/embeddings"):
                    inputs = body.get("input")
                    n = len(inputs) if isinstance(inputs, list) else 1
                    self._send(
                        {
                            "object": "list",
                            "model": model,
                            "data": [
                                {
                                    "object": "embedding",
                                    "index": i,
                                    "embedding": [0.0] * 768,
                                }
                                for i in range(n)
                            ],
                        }
                    )
                elif self.path.startswith("/api/embed"):
                    inputs = body.get("input")
                    n = len(inputs) if isinstance(inputs, list) else 1
                    self._send(
                        {"model": model, "embeddings": [[0.0] * 768 for _ in range(n)]}
                    )
                elif self.path.startswith("/v1/images/generations"):
                    self._send({"created": 0, "data": [{"b64_json": ""}]})
                else:
                    self._send({})

        return Handler
