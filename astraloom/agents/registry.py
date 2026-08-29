# -*- coding: utf-8 -*-
"""智能体注册中心。"""
from __future__ import annotations

from typing import Dict, List, Optional

from ..errors import AgentNotFound
from ..schema import AgentState, new_id


class AgentRegistry:
    """管理智能体实例的注册、查找与状态。"""

    def __init__(self) -> None:
        self.agents: Dict[str, dict] = {}

    def register(self, name: str, role: str, provider: str = "mock",
                 meta: dict = None) -> str:
        agent_id = new_id("agent")
        self.agents[agent_id] = {
            "agent_id": agent_id, "name": name, "role": role,
            "provider": provider, "state": AgentState.IDLE.value,
            "meta": meta or {},
        }
        return agent_id

    def get(self, agent_id: str) -> dict:
        if agent_id not in self.agents:
            raise AgentNotFound(f"agent {agent_id} not found")
        return self.agents[agent_id]

    def find_by_role(self, role: str) -> List[dict]:
        return [a for a in self.agents.values() if a["role"] == role]

    def find_by_name(self, name: str) -> Optional[dict]:
        for a in self.agents.values():
            if a["name"] == name:
                return a
        return None

    def list(self) -> List[dict]:
        return list(self.agents.values())

    def set_state(self, agent_id: str, state: AgentState) -> None:
        self.get(agent_id)["state"] = state.value
