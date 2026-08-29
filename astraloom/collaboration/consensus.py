# -*- coding: utf-8 -*-
"""共识引擎：多数投票 / 全票 / 加权，及多轮辩论。"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..errors import ConsensusError


class ConsensusEngine:
    """多智能体意见汇聚与共识判定。"""

    def __init__(self, threshold: float = 0.6) -> None:
        self.threshold = threshold

    def majority(self, opinions: List[str], normalize: bool = True) -> Optional[str]:
        """多数投票，返回票数最高的选项（并列取先出现者）。"""
        if not opinions:
            return None
        counts: Dict[str, int] = {}
        for o in opinions:
            key = o.strip().lower() if normalize else o
            counts[key] = counts.get(key, 0) + 1
        best = max(counts, key=lambda k: counts[k])
        return best

    def ratio(self, opinions: List[str], winner: str, normalize: bool = True) -> float:
        if not opinions:
            return 0.0
        key = winner.strip().lower() if normalize else winner
        return sum(1 for o in opinions if (o.strip().lower() if normalize else o) == key) / len(opinions)

    def consensus(self, opinions: List[str]) -> Dict[str, Any]:
        """投票并判定是否达成共识。"""
        winner = self.majority(opinions)
        if winner is None:
            raise ConsensusError("no opinions to aggregate")
        ratio = self.ratio(opinions, winner)
        reached = ratio >= self.threshold
        return {"winner": winner, "ratio": ratio, "consensus": reached,
                "opinions": opinions}

    def debate(self, topic: str, positions: List[str], judge) -> Dict[str, Any]:
        """简单辩论流程：各立场陈述，由 judge 裁决。"""
        transcript = [f"[debate] {topic}"]
        for i, pos in enumerate(positions):
            transcript.append(f"[position {i + 1}] {pos}")
        verdict = judge(transcript) if callable(judge) else "undecided"
        return {"topic": topic, "positions": positions, "verdict": verdict,
                "transcript": transcript}
