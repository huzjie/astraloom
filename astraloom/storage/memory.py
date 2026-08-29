# -*- coding: utf-8 -*-
"""进程内内存存储（用于无 SQLite 环境或测试）。"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


class MemoryStore:
    """简单的进程内 KV 存储，接口与 SqliteStore 对齐。"""

    def __init__(self) -> None:
        self.goals: Dict[str, Dict[str, Any]] = {}
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.memories: Dict[str, Dict[str, Any]] = {}
        self.checkpoints: Dict[str, Dict[str, Any]] = {}
        self.events: Dict[str, List[Dict[str, Any]]] = {}

    def upsert_goal(self, goal: Dict[str, Any]) -> None:
        self.goals[goal["goal_id"]] = goal

    def list_goals(self) -> List[Dict[str, Any]]:
        return list(self.goals.values())

    def get_goal(self, goal_id: str) -> Optional[Dict[str, Any]]:
        return self.goals.get(goal_id)

    def upsert_task(self, task: Dict[str, Any]) -> None:
        self.tasks[task["task_id"]] = task

    def list_tasks(self, goal_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if goal_id:
            return [t for t in self.tasks.values() if t.get("goal_id") == goal_id]
        return list(self.tasks.values())

    def insert_memory(self, entry: Dict[str, Any]) -> None:
        self.memories[entry["entry_id"]] = entry

    def list_memories(self, memory_type: Optional[str] = None) -> List[Dict[str, Any]]:
        if memory_type:
            return [m for m in self.memories.values() if m.get("memory_type") == memory_type]
        return list(self.memories.values())

    def search_memories(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        hits = [m for m in self.memories.values() if keyword in m.get("content", "")]
        hits.sort(key=lambda m: m.get("importance", 0), reverse=True)
        return hits[:limit]

    def save_checkpoint(self, checkpoint: Dict[str, Any]) -> None:
        self.checkpoints[checkpoint["checkpoint_id"]] = checkpoint

    def load_checkpoint(self, checkpoint_id: str) -> Optional[Dict[str, Any]]:
        return self.checkpoints.get(checkpoint_id)

    def list_checkpoints(self, goal_id: str) -> List[Dict[str, Any]]:
        return [c for c in self.checkpoints.values() if c.get("goal_id") == goal_id]

    def append_event(self, event_id: str, goal_id: str, kind: str, payload: Dict) -> None:
        self.events.setdefault(goal_id, []).append(
            {"event_id": event_id, "goal_id": goal_id, "kind": kind,
             "payload": payload, "ts": __import__("time").time()},
        )

    def list_events(self, goal_id: str) -> List[Dict[str, Any]]:
        return self.events.get(goal_id, [])
