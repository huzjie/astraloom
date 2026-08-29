# -*- coding: utf-8 -*-
"""astraloom —— 长时程多智能体协作平台（Long-Horizon Multi-Agent Collaboration Platform）。

对标 2026-08-29 OpenAI 筹备推出的「Astra」长时程多智能体协作模型：让多个 AI
智能体跨越会话、跨越数小时甚至数天，围绕一个长期目标持续协作、共享记忆、断点
续跑，最终啃下单个智能体难以完成的高难度问题。

内核纯 Python 标准库零第三方运行时依赖；``mock`` Provider 下完全离线可跑。
"""
from .version import __version__
from .config import load_config

__all__ = ["__version__", "load_config"]
