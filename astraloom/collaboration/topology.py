# -*- coding: utf-8 -*-
"""协作拓扑：定义智能体之间如何组织协同。"""
from __future__ import annotations

from typing import Callable, Dict, List

SEQUENTIAL = "sequential"
PARALLEL = "parallel"
HIERARCHICAL = "hierarchical"
DEBATE = "debate"
REDUCER = "reducer"


class Topology:
    """协作拓扑执行器。"""

    def __init__(self, name: str = SEQUENTIAL) -> None:
        self.name = name

    def run(self, tasks: List, agents: Dict[str, object], executor: Callable) -> List:
        """按拓扑调度任务执行，返回结果列表。

        executor(task, agent) -> result
        """
        if self.name == SEQUENTIAL:
            return self._sequential(tasks, agents, executor)
        if self.name == PARALLEL:
            return self._parallel(tasks, agents, executor)
        if self.name == HIERARCHICAL:
            return self._hierarchical(tasks, agents, executor)
        if self.name == DEBATE:
            return self._debate(tasks, agents, executor)
        if self.name == REDUCER:
            return self._reducer(tasks, agents, executor)
        raise ValueError(f"unknown topology: {self.name}")

    @staticmethod
    def _pick(agents: Dict[str, object], role: str):
        for a in agents.values():
            if getattr(a, "role", None) and getattr(a.role, "name", None) == role:
                return a
        return next(iter(agents.values()), None)

    def _sequential(self, tasks, agents, executor):
        agent = self._pick(agents, "executor")
        return [executor(t, agent) for t in tasks]

    def _parallel(self, tasks, agents, executor):
        from concurrent.futures import ThreadPoolExecutor, as_completed
        agent = self._pick(agents, "executor")
        results = [None] * len(tasks)
        with ThreadPoolExecutor(max_workers=len(tasks)) as ex:
            futs = {ex.submit(executor, t, agent): i for i, t in enumerate(tasks)}
            for fut in as_completed(futs):
                results[futs[fut]] = fut.result()
        return results

    def _hierarchical(self, tasks, agents, executor):
        planner = self._pick(agents, "planner")
        worker = self._pick(agents, "executor")
        out = []
        for t in tasks:
            plan = executor(t, planner)
            out.append((plan, executor(t, worker)))
        return out

    def _debate(self, tasks, agents, executor):
        candidates = [a for a in agents.values()
                      if getattr(getattr(a, "role", None), "name", None) in ("critic", "reviewer", "researcher")]
        if not candidates:
            candidates = list(agents.values())
        out = []
        for t in tasks:
            opinions = [executor(t, a) for a in candidates]
            out.append(opinions)
        return out

    def _reducer(self, tasks, agents, executor):
        workers = [a for a in agents.values()
                   if getattr(getattr(a, "role", None), "name", None) == "executor"]
        reducer = self._pick(agents, "reviewer") or (workers[0] if workers else None)
        out = []
        for t in tasks:
            partials = [executor(t, w) for w in workers]
            out.append(executor(t, reducer) if reducer else partials)
        return out
