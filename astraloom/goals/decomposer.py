# -*- coding: utf-8 -*-
"""目标分解器：把宏大目标递归拆成可执行的子目标树。

支持两种模式：
- ``rule``：基于关键词 / 语义规则做确定性拆分（离线可用）
- ``llm``：调用 Provider 做智能分解（需要配置 API Key）
"""
from __future__ import annotations

import re
from typing import Dict, List, Optional

from ..config import load_config
from ..errors import GoalError
from ..schema import Goal, GoalStatus, Priority, new_id

# 常见动词片段，用于规则式拆解
_ACTION_PATTERNS = [
    (re.compile(r"(调研|研究|分析|评估|梳理|盘点|review|research|analy)"), "research"),
    (re.compile(r"(设计|架构|规划|方案|design|architect|plan)"), "design"),
    (re.compile(r"(实现|开发|编码|构建|develop|implement|build|code)"), "implement"),
    (re.compile(r"(测试|验证|校验|test|verify|validate)"), "test"),
    (re.compile(r"(部署|发布|上线|deploy|release|ship)"), "deploy"),
    (re.compile(r"(文档|撰写|记录|document|write)"), "document"),
    (re.compile(r"(监控|运维|观察|monitor|observe)"), "monitor"),
    (re.compile(r"(优化|调优|性能|optimize|tune)"), "optimize"),
]

# 业务模块关键词，用于把「实现」阶段进一步拆成模块级子目标
_MODULE_MARKERS = ["监控", "告警", "日志", "巡检", "报表", "权限", "支付", "消息",
                   "推荐", "搜索", "风控", "结算", "审计", "通知", "统计"]


class GoalDecomposer:
    """目标分解器。"""

    def __init__(self, cfg: Optional[Dict] = None, provider=None) -> None:
        self.cfg = cfg or load_config()
        self.provider = provider
        self.max_depth = int(self.cfg.get("goals", {}).get("max_depth", 5))
        self.max_subgoals = int(self.cfg.get("goals", {}).get("max_subgoals", 12))

    def decompose(self, goal: Goal, depth: int = 0, mode: str = "rule") -> Goal:
        """分解一个目标，返回同一目标（已填充 children）。

        规则模式只拆一层（子目标为规范的执行阶段，避免逐层重匹配退化）；
        LLM 模式才递归拆分。
        """
        if depth >= self.max_depth or len(goal.children) >= self.max_subgoals:
            return goal
        if goal.status == GoalStatus.COMPLETED:
            return goal
        if mode == "llm" and self.provider is not None:
            subs = self._decompose_llm(goal)
        else:
            subs = self._decompose_rule(goal)
        for s in subs:
            goal.children.append(s)
        if mode == "llm":
            for s in subs:
                self.decompose(s, depth + 1, mode)
        return goal

    def _decompose_rule(self, goal: Goal) -> List[Goal]:
        """基于动词片段的确定性拆解；始终补齐调研/设计/实现/验证四大基础阶段。"""
        text = (goal.title + " " + goal.description).lower()
        matched = []
        for pattern, kind in _ACTION_PATTERNS:
            if pattern.search(text):
                matched.append(kind)
        # 去重保持顺序
        seen = []
        for m in matched:
            if m not in seen:
                seen.append(m)
        # 补齐基础阶段，保证目标树完整
        for default in ("research", "design", "implement", "verify"):
            if default not in seen:
                seen.append(default)
        order = ["research", "design", "implement", "test", "verify",
                 "deploy", "document", "monitor", "optimize"]
        seen.sort(key=lambda k: order.index(k) if k in order else 99)
        titles = {
            "research": ("调研与需求澄清", "研究背景、约束与验收标准"),
            "design": ("方案与架构设计", "设计实现方案与架构"),
            "implement": ("核心功能实现", "实现核心功能模块"),
            "test": ("测试与质量验证", "验证正确性并回归"),
            "verify": ("验收与评审", "对照验收标准进行评审"),
            "deploy": ("部署与发布", "部署上线与发布"),
            "document": ("文档与知识沉淀", "撰写使用文档与说明"),
            "monitor": ("持续运营与监控", "上线后持续监控与运营"),
            "optimize": ("性能优化与调优", "优化性能与提升质量"),
        }
        out = []
        for kind in seen[:self.max_subgoals]:
            title, desc = titles.get(kind, (kind, ""))
            sub = Goal(goal_id=new_id("goal"), title=title, description=desc,
                       parent_id=goal.goal_id, status=GoalStatus.PENDING)
            # 「核心功能实现」阶段按描述中的业务模块进一步拆分，形成二级目标树
            if kind == "implement":
                modules = [m for m in _MODULE_MARKERS if m in text]
                for m in modules[:4]:
                    sub.children.append(Goal(
                        goal_id=new_id("goal"), title=m + "模块实现",
                        description="实现" + m + "相关功能", parent_id=sub.goal_id,
                        status=GoalStatus.PENDING))
            out.append(sub)
        return out

    def _decompose_llm(self, goal: Goal) -> List[Goal]:
        """调用 Provider 智能分解；失败回退规则模式。"""
        prompt = (
            f"请把以下长期目标分解为不超过 {self.max_subgoals} 个可独立执行的子目标，"
            f"每行一个，格式为『子目标标题：一句话描述』：\n\n{goal.title}\n{goal.description}"
        )
        try:
            text = self.provider.complete(prompt)
        except Exception:
            return self._decompose_rule(goal)
        out = []
        for line in text.strip().splitlines():
            line = line.strip().lstrip("-*0123456789. #")
            if not line:
                continue
            if "：" in line:
                title, _, desc = line.partition("：")
            elif ":" in line:
                title, _, desc = line.partition(":")
            else:
                title, desc = line, ""
            out.append(Goal(goal_id=new_id("goal"), title=title.strip(), description=desc.strip(),
                            parent_id=goal.goal_id, status=GoalStatus.PENDING))
            if len(out) >= self.max_subgoals:
                break
        return out or self._decompose_rule(goal)
