# -*- coding: utf-8 -*-
"""策略引擎：拒绝式默认 + 规则顺序匹配。"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from ..errors import PolicyViolation

DEFAULT_RULES: List[Dict[str, Any]] = [
    {"name": "block-high-risk", "risk": "high", "decision": "deny"},
    {"name": "allow-run", "action": "run", "risk": "*", "decision": "allow"},
    {"name": "allow-plan", "action": "plan", "risk": "*", "decision": "allow"},
    {"name": "allow-read", "action": "read", "risk": "*", "decision": "allow"},
    {"name": "allow-memory-recall", "action": "recall", "risk": "*", "decision": "allow"},
    {"name": "allow-task-query", "action": "query", "risk": "*", "decision": "allow"},
    {"name": "block-exec", "action": "exec", "decision": "deny"},
    {"name": "block-write-system", "action": "write_system", "decision": "deny"},
]


class PolicyEngine:
    """按规则声明顺序做首个匹配；无匹配则落入 default_deny。"""

    def __init__(self, rules: Optional[List[Dict[str, Any]]] = None,
                 default_deny: bool = True) -> None:
        self.rules = rules or [dict(r) for r in DEFAULT_RULES]
        self.default_deny = default_deny

    def evaluate(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """context 至少含 action；可选 risk/capability。返回 {decision, matched_rule}。"""
        for rule in self.rules:
            if self._match(rule, context):
                return {"decision": rule["decision"], "matched_rule": rule.get("name", "")}
        decision = "deny" if self.default_deny else "allow"
        return {"decision": decision, "matched_rule": "default"}

    def require(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """evaluate 并在 deny 时抛出 PolicyViolation。"""
        result = self.evaluate(context)
        if result["decision"] == "deny":
            raise PolicyViolation(
                f"action denied by policy: {context.get('action')} (rule={result['matched_rule']})")
        return result

    @staticmethod
    def _match(rule: Dict[str, Any], ctx: Dict[str, Any]) -> bool:
        for key in ("action", "capability"):
            want = rule.get(key)
            if want is None:
                continue
            if ctx.get(key) != want:
                return False
        want_risk = rule.get("risk")
        if want_risk is not None and want_risk != "*":
            if ctx.get("risk") != want_risk:
                return False
        return True
