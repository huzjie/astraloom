# -*- coding: utf-8 -*-
"""追加式审计日志（JSONL）。"""
from __future__ import annotations

import json
import os
import threading
import time
from pathlib import Path
from typing import Any, Dict

from ..schema import new_id


class AuditLog:
    """线程安全的追加式 JSONL 审计日志。"""

    def __init__(self, path: str = "data/audit.jsonl") -> None:
        self.path = path
        self._lock = threading.Lock()

    def log(self, event: str, actor: str = "", goal_id: str = "",
            detail: Dict[str, Any] = None) -> str:
        record = {
            "event_id": new_id("audit"),
            "event": event,
            "actor": actor,
            "goal_id": goal_id,
            "ts": time.time(),
            "detail": detail or {},
        }
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            with open(self.path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        return record["event_id"]

    def read(self, limit: int = 100) -> list:
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        out = []
        for line in lines[-limit:]:
            line = line.strip()
            if line:
                out.append(json.loads(line))
        return out
