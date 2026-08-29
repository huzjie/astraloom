# -*- coding: utf-8 -*-
"""进度报告生成器（Markdown / JSON / HTML）。"""
from __future__ import annotations

import json
from typing import Dict

from ..schema import GoalStatus


class ProgressReport:
    """把目标树 + 状态统计渲染成可读报告。"""

    def __init__(self, tracker) -> None:
        self.tracker = tracker

    def summary(self) -> Dict:
        return {
            "overall_progress": self.tracker.overall_progress(),
            "status_counts": self.tracker.status_counts(),
            "blocked": [g.title for g in self.tracker.blocked_goals()],
            "total_goals": len(self.tracker.tree.all_goals()),
        }

    def to_markdown(self) -> str:
        s = self.summary()
        lines = ["# 目标进度报告", "",
                 f"- 总体进度：**{s['overall_progress'] * 100:.1f}%**",
                 f"- 目标总数：{s['total_goals']}",
                 f"- 状态分布：{s['status_counts']}",
                 f"- 阻塞目标：{len(s['blocked'])}", ""]
        if s["blocked"]:
            lines.append("## 阻塞目标")
            for b in s["blocked"]:
                lines.append(f"- {b}")
            lines.append("")
        lines.append("## 目标明细")
        for g in self.tracker.tree.all_goals():
            icon = {"completed": "✅", "in_progress": "🔄", "blocked": "⛔",
                    "failed": "❌"}.get(g.status.value, "⏳")
            lines.append(f"- {icon} {g.title}（{g.progress * 100:.0f}%）")
        return "\n".join(lines)

    def to_json(self) -> str:
        return json.dumps(self.summary(), ensure_ascii=False, indent=2)

    def to_html(self) -> str:
        s = self.summary()
        rows = "".join(
            f"<tr><td>{g.title}</td><td>{g.status.value}</td><td>{g.progress * 100:.0f}%</td></tr>"
            for g in self.tracker.tree.all_goals())
        return f"""<!doctype html><html lang=\"zh\"><head><meta charset=\"utf-8\"><title>目标进度报告</title>
<style>body{{font-family:sans-serif;max-width:900px;margin:auto;padding:24px}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #ddd;padding:8px;text-align:left}}th{{background:#f5f5f5}}</style>
</head><body><h1>目标进度报告</h1><p>总体进度：<strong>{s['overall_progress'] * 100:.1f}%</strong></p>
<p>状态分布：{s['status_counts']}</p>
<table><tr><th>目标</th><th>状态</th><th>进度</th></tr>{rows}</table></body></html>"""
