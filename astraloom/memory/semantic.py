# -*- coding: utf-8 -*-
"""语义记忆：可检索的知识与结论，支持向量近邻召回。"""
from __future__ import annotations

import time
from typing import Dict, List, Optional

from ..schema import MemoryEntry, new_id
from .embedding import EmbeddingIndex


class SemanticMemory:
    """语义记忆管理器，附带轻量向量索引。"""

    def __init__(self, store, embedder=None, dim: int = 64) -> None:
        self.store = store
        self.index = EmbeddingIndex(dim)

    def store_fact(self, goal_id: str, content: str, importance: float = 0.5,
                   metadata: Dict = None) -> MemoryEntry:
        entry = MemoryEntry(entry_id=new_id("sem"), memory_type="semantic", content=content,
                            goal_id=goal_id, importance=importance,
                            ts=time.time(), metadata=metadata or {})
        self.store.insert_memory(entry.to_dict())
        self.index.add(entry.entry_id, content)
        return entry

    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        hits = self.index.search(query, top_k)
        out = []
        for entry_id, score in hits:
            for e in self.store.list_memories("semantic"):
                if e.get("entry_id") == entry_id:
                    e["_score"] = round(score, 4)
                    out.append(e)
                    break
        return out

    def keyword_search(self, keyword: str, limit: int = 20) -> List[Dict]:
        return self.store.search_memories(keyword, limit)
