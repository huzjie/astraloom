# -*- coding: utf-8 -*-
"""目标树：把长期目标组织成可递归拆分的树形结构。"""
from __future__ import annotations

from typing import Dict, List, Optional

from ..errors import GoalNotFound
from ..schema import Goal, GoalStatus, Priority, new_id


class GoalTree:
    """目标树容器，提供增删查改与进度聚合。"""

    def __init__(self) -> None:
        self.roots: List[Goal] = []

    def add_root(self, goal: Goal) -> Goal:
        self.roots.append(goal)
        return goal

    def add_child(self, parent_id: str, goal: Goal) -> Goal:
        parent = self.find(parent_id)
        goal.parent_id = parent_id
        parent.children.append(goal)
        return goal

    def find(self, goal_id: str) -> Goal:
        for root in self.roots:
            found = root.find(goal_id)
            if found:
                return found
        raise GoalNotFound(f"goal {goal_id} not found")

    def get(self, goal_id: str) -> Optional[Goal]:
        try:
            return self.find(goal_id)
        except GoalNotFound:
            return None

    def all_goals(self) -> List[Goal]:
        out: List[Goal] = []
        for root in self.roots:
            out.extend(list(root.walk()))
        return out

    def to_dict(self) -> List[Dict]:
        return [r.to_dict() for r in self.roots]

    def aggregate_progress(self, goal: Optional[Goal] = None) -> float:
        """递归聚合子树进度：叶子取自身 progress，非叶子取子节点平均。"""
        if goal is None:
            if not self.roots:
                return 0.0
            return sum(self.aggregate_progress(r) for r in self.roots) / len(self.roots)
        if goal.status == GoalStatus.COMPLETED:
            return 1.0
        if not goal.children:
            return goal.progress
        return sum(self.aggregate_progress(c) for c in goal.children) / len(goal.children)


class GoalBuilder:
    """流式目标树构造器。"""

    def __init__(self) -> None:
        self.tree = GoalTree()

    def root(self, title: str, description: str = "", priority: Priority = Priority.NORMAL,
             tags: Optional[List[str]] = None) -> Goal:
        g = Goal(goal_id=new_id("goal"), title=title, description=description,
                 priority=priority, tags=tags or [])
        return self.tree.add_root(g)

    def sub(self, parent_id: str, title: str, description: str = "",
            assignee: Optional[str] = None) -> Goal:
        g = Goal(goal_id=new_id("goal"), title=title, description=description,
                 assignee=assignee, parent_id=parent_id)
        return self.tree.add_child(parent_id, g)

    def build(self) -> GoalTree:
        return self.tree
