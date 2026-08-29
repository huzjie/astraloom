# -*- coding: utf-8 -*-
"""astraloom 高层 Python SDK：一行创建长时程协作并执行。"""
from __future__ import annotations

from typing import Optional

from .config import load_config
from .orchestrator import Orchestrator
from .schema import Goal


class Astraloom:
    """面向用户的友好 SDK 入口。"""

    def __init__(self, config: Optional[str] = None) -> None:
        self.orch = Orchestrator(load_config(config))
        self.orch.add_default_team()

    def create_goal(self, title: str, description: str = "",
                    priority: str = "normal") -> Goal:
        return self.orch.create_goal(title, description, priority)

    def run(self, title: str, description: str = "") -> dict:
        goal = self.create_goal(title, description)
        return self.orch.run_goal(goal)

    def resume(self, goal_id: str):
        return self.orch.resume(goal_id)

    def report(self) -> str:
        return self.orch.report()

    def summary(self) -> dict:
        return self.orch.summary()

    def close(self) -> None:
        self.orch.close()
