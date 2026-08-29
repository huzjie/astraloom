# -*- coding: utf-8 -*-
"""工作量估算器：基于关键词与子树规模估计目标工时。"""
from __future__ import annotations

from typing import Dict

from ..schema import Goal

_HOUR_BY_VERB = {
    "调研": 4.0, "研究": 8.0, "分析": 6.0, "评估": 4.0,
    "设计": 8.0, "架构": 10.0, "规划": 6.0,
    "实现": 16.0, "开发": 20.0, "编码": 12.0, "构建": 12.0,
    "测试": 8.0, "验证": 6.0,
    "部署": 6.0, "发布": 4.0,
    "文档": 4.0, "撰写": 4.0,
    "优化": 8.0, "调优": 8.0,
}

_BASE_HOURS = 4.0


class EffortEstimator:
    """基于规则的工时估算器。"""

    def estimate(self, goal: Goal) -> float:
        """估算单个目标工时。"""
        hours = _BASE_HOURS
        for verb, h in _HOUR_BY_VERB.items():
            if verb in goal.title:
                hours = max(hours, h)
        if goal.children:
            return sum(self.estimate(c) for c in goal.children)
        return round(hours, 1)

    def estimate_tree(self, goals: Goal) -> Dict[str, float]:
        """返回 {goal_id: 估算工时}。"""
        out: Dict[str, float] = {}
        for g in goals.walk():
            out[g.goal_id] = self.estimate(g)
        return out
