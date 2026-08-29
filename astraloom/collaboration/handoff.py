# -*- coding: utf-8 -*-
"""任务交接协议：智能体之间结构化移交任务与上下文。"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..errors import HandoffError
from ..schema import Message, new_id


class HandoffManager:
    """管理智能体之间的任务交接。"""

    def __init__(self) -> None:
        self.handoffs: List[Dict[str, Any]] = []

    def handoff(self, task_id: str, from_agent: str, to_agent: str,
                context: str, goal_id: str = None) -> Message:
        """发起一次交接，返回交接消息。"""
        if from_agent == to_agent:
            raise HandoffError("cannot handoff to self")
        msg = Message(message_id=new_id("msg"), sender=from_agent, recipient=to_agent,
                      content=context, kind="handoff", goal_id=goal_id,
                      metadata={"task_id": task_id})
        self.handoffs.append({
            "task_id": task_id, "from": from_agent, "to": to_agent,
            "context": context, "goal_id": goal_id, "status": "pending",
        })
        return msg

    def accept(self, task_id: str, to_agent: str) -> None:
        for h in self.handoffs:
            if h["task_id"] == task_id and h["to"] == to_agent:
                h["status"] = "accepted"
                return
        raise HandoffError(f"no pending handoff for {task_id} -> {to_agent}")

    def pending_for(self, agent: str) -> List[Dict[str, Any]]:
        return [h for h in self.handoffs if h["to"] == agent and h["status"] == "pending"]
