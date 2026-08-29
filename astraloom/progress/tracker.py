# -*- coding: utf-8 -*-
"""进度追踪器：维护目标状态与完成度。"""
from __future__ import annotations

import time
from typing import Dict, List, Optional

from ..goals.goal import GoalTree
from ..schema import Goal, GoalStatus
from .ledger import EventLedger


class ProgressTracker:
    """追踪目标树整体进度与状态流转。"""

    def __init__(self, tree: GoalTree, ledger: Optional[EventLedger] = None) -> None:
        self.tree = tree
        self.ledger = ledger

    def set_status(self, goal_id: str, status: GoalStatus) -> Goal:
        goal = self.tree.find(goal_id)
        goal.status = status
        goal.updated_at = time.time()
        if self.ledger:
            self.ledger.log(goal_id, "status_change", {"to": status.value})
        return goal

    def set_progress(self, goal_id: str, progress: float) -> Goal:
        goal = self.tree.find(goal_id)
        goal.progress = max(0.0, min(1.0, progress))
        goal.updated_at = time.time()
        if goal.progress >= 1.0:
            goal.status = GoalStatus.COMPLETED
        elif goal.status == GoalStatus.PENDING:
            goal.status = GoalStatus.IN_PROGRESS
        if self.ledger:
            self.ledger.log(goal_id, "progress", {"progress": goal.progress})
        return goal

    def overall_progress(self) -> float:
        return self.tree.aggregate_progress()

    def status_counts(self) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for g in self.tree.all_goals():
            counts[g.status.value] = counts.get(g.status.value, 0) + 1
        return counts

    def blocked_goals(self) -> List[Goal]:
        return [g for g in self.tree.all_goals() if g.status == GoalStatus.BLOCKED]
