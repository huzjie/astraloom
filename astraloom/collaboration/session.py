# -*- coding: utf-8 -*-
"""协作会话：一次长时程协作的运行上下文与消息总线。"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from ..schema import Message, new_id


class CollaborationSession:
    """跨会话协作的上下文容器 + 消息总线。"""

    def __init__(self, goal_id: str, topology: str = "sequential") -> None:
        self.session_id = new_id("session")
        self.goal_id = goal_id
        self.topology = topology
        self.messages: List[Message] = []
        self.participants: List[str] = []
        self.started_at = time.time()
        self.meta: Dict[str, Any] = {}

    def join(self, agent_name: str) -> None:
        if agent_name not in self.participants:
            self.participants.append(agent_name)

    def broadcast(self, sender: str, content: str, kind: str = "text") -> List[Message]:
        out = []
        for p in self.participants:
            if p == sender:
                continue
            m = Message(message_id=new_id("msg"), sender=sender, recipient=p,
                        content=content, kind=kind, goal_id=self.goal_id)
            self.messages.append(m)
            out.append(m)
        return out

    def post(self, sender: str, recipient: str, content: str, kind: str = "text") -> Message:
        m = Message(message_id=new_id("msg"), sender=sender, recipient=recipient,
                    content=content, kind=kind, goal_id=self.goal_id)
        self.messages.append(m)
        return m

    def inbox(self, agent_name: str) -> List[Message]:
        return [m for m in self.messages if m.recipient == agent_name]

    def duration_s(self) -> float:
        return time.time() - self.started_at
