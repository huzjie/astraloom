# -*- coding: utf-8 -*-
"""Mock Provider：离线确定性输出，供无 API Key 时端到端演示。"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Dict, List

from .base import Provider


class MockProvider(Provider):
    """确定性 mock，不联网；对常见提示词返回结构化中文回答。"""

    name = "mock"

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.model = "mock"

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        last = ""
        for m in reversed(messages):
            if m.get("role") == "user":
                last = m.get("content", "")
                break
        return self._respond(last)

    def _respond(self, prompt: str) -> str:
        text = prompt or ""
        if "分解" in text or "拆解" in text or "子目标" in text:
            return "调研与需求澄清：明确目标、约束与验收标准\n方案与架构设计：设计实现方案\n核心实现：实现核心逻辑\n验证与测试：验证正确性"
        if "审查" in text or "打分" in text or "评价" in text:
            return "综合来看内容完整、结构清晰，给出 9 分（A 级）。建议补充边界情况说明与示例。"
        if "共识" in text or "投票" in text or "辩论" in text:
            return "方案 A 更优，建议采纳。"
        if "规划" in text or "计划" in text:
            return "1. 明确目标\n2. 拆分任务\n3. 分配角色\n4. 执行\n5. 评审\n6. 沉淀"
        if "总结" in text or "归纳" in text or "报告" in text:
            return "本次协作已完成关键任务，整体进展符合预期，产出质量良好。"
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return f"[mock] 已理解并处理任务，产出摘要：{digest[:16]}"
