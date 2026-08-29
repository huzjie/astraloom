# -*- coding: utf-8 -*-
"""纯标准库 HTTP 控制面（无 FastAPI 依赖，开箱即用）。"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional
from urllib.parse import urlparse, parse_qs

from ..orchestrator import Orchestrator


class _Handler(BaseHTTPRequestHandler):
    orch: Orchestrator = None

    def _json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _text(self, text, code=200, ctype="text/plain; charset=utf-8"):
        body = text.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        q = parse_qs(parsed.query)
        orch = _Handler.orch
        if path == "/healthz":
            return self._json({"status": "ok", "version": "1.0.0"})
        if path == "/api/v1/summary":
            return self._json(orch.summary())
        if path == "/api/v1/goals":
            return self._json({"goals": orch.tree.to_dict()})
        if path == "/api/v1/agents":
            return self._json({"agents": orch.registry.list()})
        if path == "/api/v1/memory/search":
            keyword = q.get("q", [""])[0]
            return self._json({"results": orch.semantic.keyword_search(keyword) if keyword else []})
        if path == "/api/v1/report":
            return self._text(orch.report())
        if path == "/metrics":
            return self._text(orch.metrics.render_prometheus())
        return self._json({"error": "not found"}, 404)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        orch = _Handler.orch
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        if path == "/api/v1/goals":
            goal = orch.create_goal(payload.get("title", "未命名目标"),
                                    payload.get("description", ""),
                                    payload.get("priority", "normal"))
            return self._json(goal.to_dict(), 201)
        if path.startswith("/api/v1/goals/") and path.endswith("/run"):
            goal_id = path[len("/api/v1/goals/"):-len("/run")]
            try:
                goal = orch.tree.find(goal_id)
                return self._json(orch.run_goal(goal))
            except Exception as e:  # noqa: BLE001
                return self._json({"error": str(e)}, 400)
        return self._json({"error": "not found"}, 404)

    def log_message(self, *args):
        pass


class StdlibServer:
    """纯标准库线程化 HTTP 服务。"""

    def __init__(self, orchestrator: Optional[Orchestrator] = None,
                 host: str = "0.0.0.0", port: int = 8000) -> None:
        self.orch = orchestrator or Orchestrator()
        _Handler.orch = self.orch
        self.httpd = ThreadingHTTPServer((host, port), _Handler)

    def serve_forever(self):
        self.httpd.serve_forever()

    def close(self):
        self.httpd.shutdown()
        self.orch.close()
