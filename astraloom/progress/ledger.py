# -*- coding: utf-8 -*-
"""事件账本：记录协作过程中的关键事件。"""
from __future__ import annotations

from typing import Any, Dict, List

from ..schema import new_id


class EventLedger:
    """追加式事件账本，支持按目标过滤。"""

    def __init__(self, store=None) -> None:
        self.store = store
        self.events: List[Dict[str, Any]] = []

    def log(self, goal_id: str, kind: str, payload: Dict[str, Any] = None) -> str:
        event_id = new_id("evt")
        event = {"event_id": event_id, "goal_id": goal_id, "kind": kind,
                 "payload": payload or {}}
        self.events.append(event)
        if self.store is not None:
            self.store.append_event(event_id, goal_id, kind, payload or {})
        return event_id

    def for_goal(self, goal_id: str) -> List[Dict[str, Any]]:
        if self.store is not None:
            return self.store.list_events(goal_id)
        return [e for e in self.events if e["goal_id"] == goal_id]

    def kinds(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for e in self.events:
            counts[e["kind"]] = counts.get(e["kind"], 0) + 1
        return counts
