# -*- coding: utf-8 -*-
"""智能体生命周期状态机。"""
from __future__ import annotations

from ..schema import AgentState

_TRANSITIONS = {
    AgentState.CREATED: {AgentState.IDLE, AgentState.WORKING},
    AgentState.IDLE: {AgentState.WORKING, AgentState.PAUSED, AgentState.DONE},
    AgentState.WORKING: {AgentState.WAITING, AgentState.DONE, AgentState.FAILED, AgentState.PAUSED},
    AgentState.WAITING: {AgentState.WORKING, AgentState.PAUSED, AgentState.DONE},
    AgentState.PAUSED: {AgentState.IDLE, AgentState.WORKING, AgentState.DONE},
    AgentState.FAILED: {AgentState.IDLE},
    AgentState.DONE: set(),
}


def can_transition(src: AgentState, dst: AgentState) -> bool:
    return dst in _TRANSITIONS.get(src, set())


class LifecycleManager:
    """管理一组智能体的状态。"""

    def __init__(self) -> None:
        self.states = {}

    def register(self, agent_id: str) -> None:
        self.states[agent_id] = AgentState.CREATED

    def transition(self, agent_id: str, dst: AgentState) -> AgentState:
        src = self.states.get(agent_id, AgentState.CREATED)
        if not can_transition(src, dst):
            raise ValueError(f"invalid transition {src.value} -> {dst.value} for {agent_id}")
        self.states[agent_id] = dst
        return dst

    def state_of(self, agent_id: str) -> AgentState:
        return self.states.get(agent_id, AgentState.CREATED)
