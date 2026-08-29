# -*- coding: utf-8 -*-
"""智能体角色系统。"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Role:
    """智能体角色定义。"""
    name: str
    description: str
    skills: List[str] = field(default_factory=list)
    system_prompt: str = ""

    def to_dict(self) -> Dict:
        return {"name": self.name, "description": self.description, "skills": self.skills}


ROLES: Dict[str, Role] = {
    "planner": Role(
        name="planner", description="把长期目标拆解为可执行计划并分派任务",
        skills=["decompose", "prioritize", "schedule"],
        system_prompt="你是一名资深规划者，擅长把宏大目标拆解为清晰、可执行、可验收的子任务。",
    ),
    "executor": Role(
        name="executor", description="执行具体任务并产出结果",
        skills=["implement", "code", "write"],
        system_prompt="你是一名执行者，专注高质量完成任务并明确汇报产出。",
    ),
    "reviewer": Role(
        name="reviewer", description="审查他人产出、把关质量、提出改进",
        skills=["review", "critique", "verify"],
        system_prompt="你是一名严格的审查者，善于发现漏洞与风险，给出可执行的改进建议。",
    ),
    "researcher": Role(
        name="researcher", description="调研、检索、收集信息并形成结论",
        skills=["research", "search", "summarize"],
        system_prompt="你是一名研究员，擅长从多源信息中提炼关键事实与结论。",
    ),
    "critic": Role(
        name="critic", description="从多角度质疑方案、寻找反例与盲区",
        skills=["debate", "adversarial", "risk"],
        system_prompt="你是一名挑剔的质疑者，从反面推敲每一个方案，主动寻找反例与盲区。",
    ),
}


def get_role(name: str) -> Role:
    return ROLES.get(name, Role(name=name, description="通用智能体"))
