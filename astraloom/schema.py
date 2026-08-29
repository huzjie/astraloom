# -*- coding: utf-8 -*-
"""核心数据模型（dataclass）。"""
from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional


def new_id(prefix: str = "") -> str:
    """生成带前缀的唯一 ID。"""
    return (prefix + "-" if prefix else "") + uuid.uuid4().hex[:12]


def now() -> float:
    """当前时间戳（秒）。"""
    return time.time()


class GoalStatus(str, Enum):
    PENDING = "pending"
    PLANNING = "planning"
    IN_PROGRESS = "in_progress"
    BLOCKED = "blocked"
    REVIEW = "review"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Priority(str, Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Goal:
    """长期目标节点，可递归拆分出子目标树。"""
    goal_id: str
    title: str
    description: str = ""
    status: GoalStatus = GoalStatus.PENDING
    priority: Priority = Priority.NORMAL
    parent_id: Optional[str] = None
    children: List["Goal"] = field(default_factory=list)
    assignee: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    estimated_hours: float = 0.0
    progress: float = 0.0
    created_at: float = field(default_factory=now)
    updated_at: float = field(default_factory=now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        d = {k: v for k, v in self.__dict__.items() if k != "children"}
        d["status"] = self.status.value
        d["priority"] = self.priority.value
        d["children"] = [c.to_dict() for c in self.children]
        return d

    def walk(self):
        """深度优先遍历整棵目标树。"""
        yield self
        for c in self.children:
            yield from c.walk()

    def find(self, goal_id: str) -> Optional["Goal"]:
        for g in self.walk():
            if g.goal_id == goal_id:
                return g
        return None

    def leaf_count(self) -> int:
        if not self.children:
            return 1
        return sum(c.leaf_count() for c in self.children)


class AgentState(str, Enum):
    """智能体生命周期。"""
    CREATED = "created"
    IDLE = "idle"
    WORKING = "working"
    WAITING = "waiting"
    PAUSED = "paused"
    DONE = "done"
    FAILED = "failed"


@dataclass
class Task:
    """派发给智能体的原子任务。"""
    task_id: str
    goal_id: str
    role: str
    instruction: str
    status: str = "pending"          # pending / running / done / failed / blocked
    assignee: Optional[str] = None
    depends_on: List[str] = field(default_factory=list)
    result: Optional[str] = None
    retries: int = 0
    created_at: float = field(default_factory=now)
    started_at: Optional[float] = None
    finished_at: Optional[float] = None

    def to_dict(self) -> Dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class Message:
    """智能体之间的消息。"""
    message_id: str
    sender: str
    recipient: str
    content: str
    kind: str = "text"               # text / handoff / question / answer / review
    goal_id: Optional[str] = None
    ts: float = field(default_factory=now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class Checkpoint:
    """长时程任务的检查点，用于断点续跑。"""
    checkpoint_id: str
    goal_id: str
    state: Dict[str, Any]
    label: str = ""
    created_at: float = field(default_factory=now)

    def to_dict(self) -> Dict[str, Any]:
        return self.__dict__.copy()


@dataclass
class MemoryEntry:
    """一条持久记忆。"""
    entry_id: str
    memory_type: str                 # episodic / semantic / procedural
    content: str
    goal_id: Optional[str] = None
    agent: Optional[str] = None
    importance: float = 0.5
    ts: float = field(default_factory=now)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return self.__dict__.copy()
