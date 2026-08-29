# -*- coding: utf-8 -*-
"""长时程协作编排器：把目标分解、智能体协作、记忆、调度、进度串成完整闭环。

这是 astraloom 的「心脏」——对标 OpenAI Astra 的多智能体长期协作：围绕一个长期
目标，跨越多次运行、多次会话，持续分解、执行、评审、检查点、续跑。
"""
from __future__ import annotations

import time
from typing import Any, Dict, List, Optional

from .agents.agent import Agent
from .agents.registry import AgentRegistry
from .agents.roles import get_role
from .collaboration.consensus import ConsensusEngine
from .collaboration.reviewer import Reviewer
from .collaboration.session import CollaborationSession
from .collaboration.topology import Topology
from .config import load_config
from .goals.decomposer import GoalDecomposer
from .goals.estimator import EffortEstimator
from .goals.goal import GoalTree
from .memory.checkpoint import CheckpointManager
from .memory.episodic import EpisodicMemory
from .memory.procedural import ProceduralMemory
from .memory.semantic import SemanticMemory
from .observability.metrics import MetricsRegistry
from .progress.ledger import EventLedger
from .progress.report import ProgressReport
from .progress.tracker import ProgressTracker
from .providers import get_provider
from .scheduler.queue import PersistentQueue
from .scheduler.retry import Retryable, RetryPolicy
from .schema import Goal, GoalStatus, Priority, Task, new_id
from .security.audit import AuditLog
from .security.policy import PolicyEngine
from .storage.memory import MemoryStore
from .storage.sqlite import SqliteStore


def make_store(cfg: Dict):
    """按配置选择存储后端。"""
    backend = cfg.get("memory", {}).get("backend", "sqlite")
    if backend == "memory":
        return MemoryStore()
    return SqliteStore(cfg.get("memory", {}).get("db_path", "data/astraloom.db"))


class Orchestrator:
    """长时程多智能体协作编排器。"""

    def __init__(self, cfg: Optional[Dict] = None) -> None:
        self.cfg = cfg or load_config()
        self.store = make_store(self.cfg)
        self.tree = GoalTree()
        self.registry = AgentRegistry()
        self.agents: Dict[str, Agent] = {}
        self.metrics = MetricsRegistry()
        self.policy = PolicyEngine(default_deny=self.cfg.get("security", {}).get("default_deny", True))
        self.audit = AuditLog(self.cfg.get("security", {}).get("audit_log", "data/audit.jsonl"))
        self.ledger = EventLedger(self.store)
        self.tracker = ProgressTracker(self.tree, self.ledger)
        self.episodic = EpisodicMemory(self.store)
        self.semantic = SemanticMemory(self.store)
        self.procedural = ProceduralMemory(self.store)
        self.checkpoints = CheckpointManager(self.store)
        self.decomposer = GoalDecomposer(self.cfg)
        self.estimator = EffortEstimator()
        self.reviewer = Reviewer()
        self.consensus = ConsensusEngine(
            threshold=self.cfg.get("collaboration", {}).get("consensus_threshold", 0.6))
        self.queue = PersistentQueue(self.cfg.get("scheduler", {}).get("queue_dir", "data/queue") + "/queue.db")
        self.topology = Topology(self.cfg.get("collaboration", {}).get("default_topology", "sequential"))
        self.default_provider = self.cfg.get("providers", {}).get("default", "mock")
        self.sessions: List[CollaborationSession] = []

    # ---- 智能体装配 ----
    def add_agent(self, name: str, role: str, provider: str = None,
                  provider_config: dict = None) -> Agent:
        agent = Agent(name=name, role=role, provider=provider or self.default_provider,
                      provider_config=provider_config or {}, episodic=self.episodic,
                      metrics=self.metrics)
        self.agents[name] = agent
        self.registry.register(name=name, role=role, provider=provider or self.default_provider)
        return agent

    def add_default_team(self) -> List[Agent]:
        """装配一支默认协作团队：规划/执行/审查/研究/质疑。"""
        return [
            self.add_agent("planner", "planner"),
            self.add_agent("executor", "executor"),
            self.add_agent("reviewer", "reviewer"),
            self.add_agent("researcher", "researcher"),
            self.add_agent("critic", "critic"),
        ]

    # ---- 目标 ----
    def create_goal(self, title: str, description: str = "",
                    priority: str = "normal") -> Goal:
        goal = Goal(goal_id=new_id("goal"), title=title, description=description,
                    priority=Priority(priority))
        self.tree.add_root(goal)
        self.decomposer.decompose(goal, mode="rule")
        self.ledger.log(goal.goal_id, "goal_created", {"title": title})
        return goal

    def plan_goal(self, goal: Goal) -> Dict[str, Any]:
        """规划：估算工时、生成执行任务列表。"""
        hours = self.estimator.estimate(goal)
        tasks = []
        for leaf in [g for g in goal.walk() if not g.children]:
            tasks.append(Task(task_id=new_id("task"), goal_id=goal.goal_id,
                              role=self._role_for(leaf), instruction=leaf.title))
        return {"goal_id": goal.goal_id, "estimated_hours": hours, "tasks": tasks}

    def _role_for(self, goal: Goal) -> str:
        t = goal.title
        if "调研" in t or "研究" in t or "分析" in t:
            return "researcher"
        if "测试" in t or "验证" in t or "审查" in t or "评审" in t:
            return "reviewer"
        if "设计" in t or "规划" in t or "方案" in t:
            return "planner"
        return "executor"

    # ---- 执行 ----
    def run_goal(self, goal: Goal, checkpoint: bool = True) -> Dict[str, Any]:
        """执行一个目标：分解 -> 派发 -> 评审 -> 检查点。"""
        self.policy.require({"action": "run", "risk": "low"})
        session = CollaborationSession(goal.goal_id, self.topology.name)
        self.sessions.append(session)
        goal.status = GoalStatus.IN_PROGRESS
        self.ledger.log(goal.goal_id, "run_started", {"topology": self.topology.name})

        plan = self.plan_goal(goal)
        for task in plan["tasks"]:
            session.join(self._agent_name_for(task.role))
            self._run_task(task, goal, session)

        # 评审环节：executor 产出交给 reviewer 把关
        self._review_goal(goal, session)

        goal.status = GoalStatus.COMPLETED
        goal.progress = 1.0
        self.ledger.log(goal.goal_id, "run_finished", {"estimated_hours": plan["estimated_hours"]})
        if checkpoint:
            self.checkpoints.save(goal.goal_id, {
                "goal": goal.to_dict(), "status": "completed",
            }, label="auto")
        self.audit.log("goal_completed", goal_id=goal.goal_id,
                       detail={"title": goal.title, "hours": plan["estimated_hours"]})
        return {"goal_id": goal.goal_id, "status": goal.status.value,
                "tasks": len(plan["tasks"]), "estimated_hours": plan["estimated_hours"]}

    def _agent_name_for(self, role: str) -> str:
        for name, agent in self.agents.items():
            if agent.role.name == role:
                return name
        return "executor"

    def _run_task(self, task: Task, goal: Goal, session: CollaborationSession) -> str:
        agent = self.agents.get(self._agent_name_for(task.role), next(iter(self.agents.values())))
        retry = Retryable(RetryPolicy(max_retries=2, base_delay=0.3))
        try:
            result = retry.call(lambda: agent.run(task))
        except Exception as e:  # noqa: BLE001
            result = f"[error] {e}"
            task.status = "failed"
        task.status = "done"
        task.result = result
        self.episodic.record(goal.goal_id, agent.name, f"执行[{task.role}] {task.instruction[:60]}",
                             metadata={"result": result[:200]})
        self.ledger.log(goal.goal_id, "task_done", {"task_id": task.task_id, "role": task.role})
        return result

    def _review_goal(self, goal: Goal, session: CollaborationSession) -> None:
        """调用 reviewer 审查，critic 质疑，最终共识判定。"""
        reviewer = self.agents.get("reviewer")
        critic = self.agents.get("critic")
        opinions = []
        if reviewer is not None:
            opinions.append(reviewer.provider.complete(f"请审查目标「{goal.title}」的完成质量。"))
        if critic is not None:
            opinions.append(critic.provider.complete(f"请质疑目标「{goal.title}」是否存在遗漏。"))
        if opinions:
            try:
                result = self.consensus.consensus(opinions)
                self.ledger.log(goal.goal_id, "review", result)
                self.semantic.store_fact(goal.goal_id, f"目标「{goal.title}」评审结论：{result['winner'][:200]}")
            except Exception:  # noqa: BLE001
                pass

    # ---- 续跑 ----
    def resume(self, goal_id: str) -> Optional[Dict[str, Any]]:
        """从最近检查点恢复目标。"""
        state = self.checkpoints.resume_goal(goal_id)
        if state is None:
            return None
        self.ledger.log(goal_id, "resumed", {"checkpoint": state.get("status")})
        return state

    # ---- 报告 ----
    def report(self) -> str:
        return ProgressReport(self.tracker).to_markdown()

    def summary(self) -> Dict[str, Any]:
        return ProgressReport(self.tracker).summary()

    def close(self) -> None:
        if hasattr(self.store, "close"):
            self.store.close()
        self.queue.close()
