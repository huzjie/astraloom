# -*- coding: utf-8 -*-
"""检查点管理：长时程任务断点续跑的核心。"""
from __future__ import annotations

import json
import time
from typing import Any, Dict, List, Optional

from ..errors import CheckpointError
from ..schema import Checkpoint, new_id


class CheckpointManager:
    """把运行状态序列化保存，支持任意时刻恢复。"""

    def __init__(self, store) -> None:
        self.store = store

    def save(self, goal_id: str, state: Dict[str, Any], label: str = "") -> Checkpoint:
        cp = Checkpoint(checkpoint_id=new_id("ckpt"), goal_id=goal_id,
                        state=json.loads(json.dumps(state, default=str)),
                        label=label or time.strftime("%Y-%m-%d %H:%M:%S"),
                        created_at=time.time())
        self.store.save_checkpoint(cp.to_dict())
        return cp

    def latest(self, goal_id: str) -> Optional[Dict]:
        cps = self.store.list_checkpoints(goal_id)
        return cps[0] if cps else None

    def restore(self, checkpoint_id: str) -> Dict[str, Any]:
        cp = self.store.load_checkpoint(checkpoint_id)
        if cp is None:
            raise CheckpointError(f"checkpoint {checkpoint_id} not found")
        return cp["state"]

    def resume_goal(self, goal_id: str) -> Optional[Dict[str, Any]]:
        """恢复某目标的最新状态；无则返回 None。"""
        latest = self.latest(goal_id)
        return latest["state"] if latest else None
