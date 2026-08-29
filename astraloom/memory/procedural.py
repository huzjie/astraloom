# -*- coding: utf-8 -*-
"""程序性记忆：可复用的「怎么做」工作流与最佳实践。"""
from __future__ import annotations

import time
from typing import Dict, List, Optional

from ..schema import MemoryEntry, new_id


class ProceduralMemory:
    """程序性记忆管理器。"""

    def __init__(self, store) -> None:
        self.store = store

    def remember_how(self, name: str, steps: List[str], goal_id: Optional[str] = None,
                     importance: float = 0.7) -> MemoryEntry:
        content = "【" + name + "】\n" + "\n".join(f"{i + 1}. {s}" for i, s in enumerate(steps))
        entry = MemoryEntry(entry_id=new_id("pro"), memory_type="procedural", content=content,
                            goal_id=goal_id, importance=importance, ts=time.time(),
                            metadata={"name": name, "steps": steps})
        self.store.insert_memory(entry.to_dict())
        return entry

    def list_procedures(self) -> List[Dict]:
        return self.store.list_memories("procedural")

    def find_procedure(self, keyword: str) -> Optional[Dict]:
        for p in self.store.list_memories("procedural"):
            meta = p.get("metadata", {})
            if keyword in meta.get("name", "") or keyword in p.get("content", ""):
                return p
        return None
