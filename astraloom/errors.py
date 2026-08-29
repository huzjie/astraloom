# -*- coding: utf-8 -*-
"""astraloom 统一异常体系。"""


class AstraloomError(Exception):
    """所有 astraloom 异常的基类。"""


class ConfigError(AstraloomError):
    """配置加载或校验错误。"""


class GoalError(AstraloomError):
    """目标分解 / 校验错误。"""


class GoalNotFound(GoalError):
    """目标不存在。"""


class MemoryError(AstraloomError):
    """记忆读写错误。"""


class CheckpointError(AstraloomError):
    """检查点 / 续跑错误。"""


class AgentError(AstraloomError):
    """智能体执行错误。"""


class AgentNotFound(AgentError):
    """智能体不存在。"""


class CollaborationError(AstraloomError):
    """协作协议错误。"""


class ConsensusError(CollaborationError):
    """共识未达成。"""


class HandoffError(CollaborationError):
    """任务交接错误。"""


class SchedulerError(AstraloomError):
    """调度错误。"""


class QueueEmpty(SchedulerError):
    """持久队列为空。"""


class ProviderError(AstraloomError):
    """LLM Provider 错误。"""


class RateLimitError(ProviderError):
    """Provider 触发限流。"""


class PolicyViolation(AstraloomError):
    """安全策略违规。"""


class StorageError(AstraloomError):
    """存储层错误。"""
