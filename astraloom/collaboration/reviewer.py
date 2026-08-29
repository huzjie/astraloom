# -*- coding: utf-8 -*-
"""审查者：对产出做质量把关与打分。"""
from __future__ import annotations

import re
from typing import Any, Dict, List

_ISSUE_HINTS = [
    (re.compile(r"(TODO|FIXME|XXX)"), "遗留待办标记"),
    (re.compile(r"(password|secret|token|api[_-]?key)\s*=\s*['\"][^'\"]+"), "疑似硬编码密钥"),
    (re.compile(r"(\berror\b|\bexcept\s*:)"), "异常处理需复核"),
]


class Reviewer:
    """基于规则的轻量审查器，可叠加 Provider 做 LLM 审查。"""

    def __init__(self, provider=None) -> None:
        self.provider = provider

    def review(self, content: str) -> Dict[str, Any]:
        issues = []
        for pattern, label in _ISSUE_HINTS:
            if pattern.search(content):
                issues.append({"label": label, "severity": "warning"})
        score = max(0.0, 10.0 - len(issues) * 1.5)
        grade = "A" if score >= 9 else ("B" if score >= 7 else ("C" if score >= 5 else "D"))
        return {"score": round(score, 1), "grade": grade, "issues": issues,
                "passed": not issues, "content_length": len(content)}

    def review_with_llm(self, content: str, rubric: str = "") -> Dict[str, Any]:
        base = self.review(content)
        if self.provider is not None:
            try:
                prompt = f"请按以下标准审查这段内容并给出 1-10 分与改进建议：\n{rubric or '正确性/完整性/清晰度'}\n\n{content[:2000]}"
                opinion = self.provider.complete(prompt)
                base["llm_opinion"] = opinion
            except Exception as e:  # noqa: BLE001
                base["llm_error"] = str(e)
        return base
