# -*- coding: utf-8 -*-
"""情景记忆：记录「谁在何时做了什么、结果如何」。"""
from __future__ import annotations

import time
from typing import Dict, List, Optional

from ..schema import MemoryEntry, new_id


class EpisodicMemory:
    """情景记忆管理器，可插拔后端存储。"""

    def __init__(self, store, embedder=None) -> None:
        self.store = store
        self.embedder = embedder

    def record(self, goal_id: str, agent: str, content: str,
               importance: float = 0.5, metadata: Dict = None) -> MemoryEntry:
        entry = MemoryEntry(entry_id=new_id("epi"), memory_type="episodic", content=content,
                            goal_id=goal_id, agent=agent, importance=importance,
                            ts=time.time(), metadata=metadata or {})
        self.store.insert_memory(entry.to_dict())
        return entry

    def recall(self, goal_id: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """按时间倒序取回情景记忆。"""
        entries = self.store.list_memories("episodic")
        if goal_id:
            entries = [e for e in entries if e.get("goal_id") == goal_id]
        entries = sorted(entries, key=lambda e: e.get("ts", 0), reverse=True)
        return entries[:limit]

    def recent_context(self, goal_id: str, window: int = 10) -> str:
        """把最近 N 条情景记忆拼成给模型的上下文。"""
        entries = self.recall(goal_id, window)
        lines = [f"- [{e.get('agent', '?')}] {e.get('content', '')}" for e in entries]
        return "\n".join(lines)
