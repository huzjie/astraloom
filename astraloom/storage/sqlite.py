# -*- coding: utf-8 -*-
"""SQLite 持久化存储（纯标准库 sqlite3）。"""
from __future__ import annotations

import json
import os
import sqlite3
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

_SCHEMA = """
CREATE TABLE IF NOT EXISTS goals (
    goal_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    status TEXT DEFAULT 'pending',
    priority TEXT DEFAULT 'normal',
    parent_id TEXT,
    assignee TEXT,
    tags TEXT DEFAULT '[]',
    estimated_hours REAL DEFAULT 0,
    progress REAL DEFAULT 0,
    created_at REAL,
    updated_at REAL,
    metadata TEXT DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS tasks (
    task_id TEXT PRIMARY KEY,
    goal_id TEXT,
    role TEXT,
    instruction TEXT,
    status TEXT DEFAULT 'pending',
    assignee TEXT,
    depends_on TEXT DEFAULT '[]',
    result TEXT,
    retries INTEGER DEFAULT 0,
    created_at REAL,
    started_at REAL,
    finished_at REAL
);
CREATE TABLE IF NOT EXISTS memories (
    entry_id TEXT PRIMARY KEY,
    memory_type TEXT,
    content TEXT,
    goal_id TEXT,
    agent TEXT,
    importance REAL DEFAULT 0.5,
    ts REAL,
    metadata TEXT DEFAULT '{}'
);
CREATE TABLE IF NOT EXISTS checkpoints (
    checkpoint_id TEXT PRIMARY KEY,
    goal_id TEXT,
    state TEXT,
    label TEXT DEFAULT '',
    created_at REAL
);
CREATE TABLE IF NOT EXISTS events (
    event_id TEXT PRIMARY KEY,
    goal_id TEXT,
    kind TEXT,
    payload TEXT,
    ts REAL
);
"""


class SqliteStore:
    """线程安全的 SQLite 存储。"""

    def __init__(self, db_path: str = "data/astraloom.db") -> None:
        self.db_path = db_path
        self._lock = threading.RLock()
        self._conn: Optional[sqlite3.Connection] = None
        self._init()

    def _init(self) -> None:
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            self._conn.executescript(_SCHEMA)
            self._conn.commit()

    def _execute(self, sql: str, params: tuple = ()) -> sqlite3.Cursor:
        with self._lock:
            cur = self._conn.execute(sql, params)
            self._conn.commit()
            return cur

    def _query(self, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        with self._lock:
            cur = self._conn.execute(sql, params)
            return [dict(r) for r in cur.fetchall()]

    # ---- goals ----
    def upsert_goal(self, goal: Dict[str, Any]) -> None:
        self._execute(
            "INSERT OR REPLACE INTO goals (goal_id,title,description,status,priority,parent_id,"
            "assignee,tags,estimated_hours,progress,created_at,updated_at,metadata) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (goal["goal_id"], goal["title"], goal.get("description", ""),
             goal.get("status", "pending"), goal.get("priority", "normal"),
             goal.get("parent_id"), goal.get("assignee"),
             json.dumps(goal.get("tags", [])), goal.get("estimated_hours", 0.0),
             goal.get("progress", 0.0), goal.get("created_at"), goal.get("updated_at"),
             json.dumps(goal.get("metadata", {}))),
        )

    def list_goals(self) -> List[Dict[str, Any]]:
        return self._query("SELECT * FROM goals ORDER BY created_at")

    def get_goal(self, goal_id: str) -> Optional[Dict[str, Any]]:
        rows = self._query("SELECT * FROM goals WHERE goal_id=?", (goal_id,))
        return rows[0] if rows else None

    # ---- tasks ----
    def upsert_task(self, task: Dict[str, Any]) -> None:
        self._execute(
            "INSERT OR REPLACE INTO tasks (task_id,goal_id,role,instruction,status,assignee,"
            "depends_on,result,retries,created_at,started_at,finished_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            (task["task_id"], task.get("goal_id"), task.get("role"), task.get("instruction"),
             task.get("status", "pending"), task.get("assignee"),
             json.dumps(task.get("depends_on", [])), task.get("result"),
             task.get("retries", 0), task.get("created_at"), task.get("started_at"),
             task.get("finished_at")),
        )

    def list_tasks(self, goal_id: Optional[str] = None) -> List[Dict[str, Any]]:
        if goal_id:
            return self._query("SELECT * FROM tasks WHERE goal_id=?", (goal_id,))
        return self._query("SELECT * FROM tasks ORDER BY created_at")

    # ---- memories ----
    def insert_memory(self, entry: Dict[str, Any]) -> None:
        self._execute(
            "INSERT OR REPLACE INTO memories (entry_id,memory_type,content,goal_id,agent,"
            "importance,ts,metadata) VALUES (?,?,?,?,?,?,?,?)",
            (entry["entry_id"], entry["memory_type"], entry["content"],
             entry.get("goal_id"), entry.get("agent"), entry.get("importance", 0.5),
             entry.get("ts"), json.dumps(entry.get("metadata", {}))),
        )

    def list_memories(self, memory_type: Optional[str] = None) -> List[Dict[str, Any]]:
        if memory_type:
            return self._query("SELECT * FROM memories WHERE memory_type=?", (memory_type,))
        return self._query("SELECT * FROM memories ORDER BY ts DESC")

    def search_memories(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        return self._query(
            "SELECT * FROM memories WHERE content LIKE ? ORDER BY importance DESC LIMIT ?",
            ("%" + keyword + "%", limit),
        )

    # ---- checkpoints ----
    def save_checkpoint(self, checkpoint: Dict[str, Any]) -> None:
        self._execute(
            "INSERT OR REPLACE INTO checkpoints (checkpoint_id,goal_id,state,label,created_at) "
            "VALUES (?,?,?,?,?)",
            (checkpoint["checkpoint_id"], checkpoint["goal_id"],
             json.dumps(checkpoint["state"]), checkpoint.get("label", ""),
             checkpoint.get("created_at")),
        )

    def load_checkpoint(self, checkpoint_id: str) -> Optional[Dict[str, Any]]:
        rows = self._query("SELECT * FROM checkpoints WHERE checkpoint_id=?", (checkpoint_id,))
        if not rows:
            return None
        row = rows[0]
        row["state"] = json.loads(row.get("state", "{}"))
        return row

    def list_checkpoints(self, goal_id: str) -> List[Dict[str, Any]]:
        return self._query("SELECT * FROM checkpoints WHERE goal_id=? ORDER BY created_at DESC",
                           (goal_id,))

    # ---- events ----
    def append_event(self, event_id: str, goal_id: str, kind: str, payload: Dict) -> None:
        self._execute(
            "INSERT INTO events (event_id,goal_id,kind,payload,ts) VALUES (?,?,?,?,?)",
            (event_id, goal_id, kind, json.dumps(payload), __import__("time").time()),
        )

    def list_events(self, goal_id: str) -> List[Dict[str, Any]]:
        return self._query("SELECT * FROM events WHERE goal_id=? ORDER BY ts", (goal_id,))

    def close(self) -> None:
        if self._conn:
            self._conn.close()
