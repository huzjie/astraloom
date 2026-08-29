# -*- coding: utf-8 -*-
"""持久任务队列（基于 SQLite，支持断点续投）。"""
from __future__ import annotations

import json
import sqlite3
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

from ..errors import QueueEmpty
from ..schema import Task, new_id


class PersistentQueue:
    """持久化 FIFO 任务队列，任务状态落盘，崩溃后可恢复。"""

    def __init__(self, db_path: str = "data/queue.db") -> None:
        self.db_path = db_path
        self._lock = threading.RLock()
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.execute(
            "CREATE TABLE IF NOT EXISTS queue (task_id TEXT PRIMARY KEY, payload TEXT, "
            "status TEXT DEFAULT 'pending', created_at REAL)")
        self._conn.commit()

    def push(self, task: Task) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO queue (task_id, payload, status, created_at) VALUES (?,?,?,?)",
                (task.task_id, json.dumps(task.to_dict()), "pending", task.created_at))
            self._conn.commit()

    def pop(self) -> Task:
        """取出最早一条 pending 任务并标记 running。"""
        with self._lock:
            row = self._conn.execute(
                "SELECT task_id, payload FROM queue WHERE status='pending' "
                "ORDER BY created_at LIMIT 1").fetchone()
            if row is None:
                raise QueueEmpty("queue is empty")
            self._conn.execute("UPDATE queue SET status='running' WHERE task_id=?", (row[0],))
            self._conn.commit()
        return Task(**json.loads(row[1]))

    def complete(self, task_id: str, result: str = "") -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE queue SET status='done' WHERE task_id=?", (task_id,))
            self._conn.commit()

    def fail(self, task_id: str) -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE queue SET status='failed' WHERE task_id=?", (task_id,))
            self._conn.commit()

    def size(self) -> int:
        with self._lock:
            row = self._conn.execute(
                "SELECT COUNT(*) FROM queue WHERE status='pending'").fetchone()
            return int(row[0])

    def pending(self) -> List[Task]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT payload FROM queue WHERE status='pending' ORDER BY created_at").fetchall()
        return [Task(**json.loads(r[0])) for r in rows]

    def requeue_failed(self) -> int:
        """把 failed 任务重新入队。"""
        with self._lock:
            cur = self._conn.execute(
                "UPDATE queue SET status='pending' WHERE status='failed'")
            self._conn.commit()
            return cur.rowcount

    def close(self) -> None:
        self._conn.close()
