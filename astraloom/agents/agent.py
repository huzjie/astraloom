# -*- coding: utf-8 -*-
"""智能体基类 + ReAct 式执行循环。"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List, Optional

from ..memory.episodic import EpisodicMemory
from ..observability.metrics import MetricsRegistry
from ..providers import get_provider
from ..schema import AgentState, Message, Task, new_id
from .roles import get_role

_ACTION_RE = re.compile(r"(?:Action|ACTION|动作)[：:]\s*(\w+)")


class Agent:
    """一个长时程智能体，具备角色、Provider、记忆与工具。"""

    def __init__(self, name: str, role: str = "executor", provider: str = "mock",
                 provider_config: dict = None, tools: dict = None,
                 episodic: EpisodicMemory = None, metrics: MetricsRegistry = None,
                 max_steps: int = 6) -> None:
        self.name = name
        self.agent_id = new_id("agent")
        self.role = get_role(role)
        self.provider = get_provider(provider, provider_config or {})
        self.tools = tools or {}
        self.episodic = episodic
        self.metrics = metrics
        self.max_steps = max_steps
        self.state = AgentState.IDLE

    # ---- 工具 ----
    def register_tool(self, name: str, fn) -> None:
        self.tools[name] = fn

    def call_tool(self, name: str, **kwargs) -> Any:
        if name not in self.tools:
            raise KeyError(f"tool {name} not registered")
        return self.tools[name](**kwargs)

    # ---- 执行 ----
    def run(self, task: Task) -> str:
        """ReAct 式循环执行任务，返回最终产出文本。"""
        self.state = AgentState.WORKING
        history = [{"role": "system", "content": self.role.system_prompt},
                   {"role": "user", "content": task.instruction}]
        final = ""
        for _ in range(self.max_steps):
            raw = self.provider.chat(history)
            action = _ACTION_RE.search(raw)
            if action and action.group(1) in self.tools:
                tool = action.group(1)
                result = self.call_tool(tool, task=task.instruction)
                history.append({"role": "assistant", "content": raw})
                history.append({"role": "user",
                                "content": f"工具 {tool} 返回：{result}"})
                final = result
                continue
            final = raw
            break
        self.state = AgentState.DONE
        self._record(task, final)
        return final

    def _record(self, task: Task, result: str) -> None:
        if self.episodic is not None:
            self.episodic.record(task.goal_id, self.name, f"完成[{task.role}] {task.instruction[:80]}",
                                 metadata={"result": result[:200]})
        if self.metrics is not None:
            self.metrics.counter("agent_tasks_total").inc()

    def send(self, recipient: str, content: str, goal_id: str = None,
             kind: str = "text") -> Message:
        return Message(message_id=new_id("msg"), sender=self.name, recipient=recipient,
                       content=content, goal_id=goal_id, kind=kind)
