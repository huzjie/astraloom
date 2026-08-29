# -*- coding: utf-8 -*-
"""FastAPI 控制面（可选依赖）。若未安装 fastapi，可回退 stdlib_server。"""
from __future__ import annotations

from typing import Optional

from ..orchestrator import Orchestrator


def create_app(orchestrator: Optional[Orchestrator] = None):
    """构建 FastAPI 应用；orchestrator 为 None 时内部自建。"""
    try:
        from fastapi import FastAPI
        from fastapi.responses import PlainTextResponse, JSONResponse
    except ImportError as e:  # pragma: no cover
        raise ImportError("fastapi not installed; use `astraloom.api.stdlib_server` instead") from e

    orch = orchestrator or Orchestrator()
    app = FastAPI(title="astraloom", version="1.0.0",
                  description="长时程多智能体协作平台控制面")

    @app.get("/healthz")
    def healthz():
        return {"status": "ok", "version": "1.0.0"}

    @app.get("/api/v1/summary")
    def summary():
        return orch.summary()

    @app.get("/api/v1/goals")
    def goals():
        return {"goals": orch.tree.to_dict()}

    @app.post("/api/v1/goals")
    def create_goal(payload: dict):
        goal = orch.create_goal(payload.get("title", "未命名目标"),
                                payload.get("description", ""),
                                payload.get("priority", "normal"))
        return goal.to_dict()

    @app.post("/api/v1/goals/{goal_id}/run")
    def run_goal(goal_id: str):
        goal = orch.tree.find(goal_id)
        return orch.run_goal(goal)

    @app.get("/api/v1/agents")
    def agents():
        return {"agents": orch.registry.list()}

    @app.get("/api/v1/memory/search")
    def memory_search(q: str = ""):
        return {"results": orch.semantic.keyword_search(q) if q else []}

    @app.get("/api/v1/report")
    def report():
        return PlainTextResponse(orch.report())

    @app.get("/metrics")
    def metrics():
        return PlainTextResponse(orch.metrics.render_prometheus())

    return app
