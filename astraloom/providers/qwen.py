# -*- coding: utf-8 -*-
"""阿里通义千问 Qwen Provider（OpenAI 兼容模式）。"""
from __future__ import annotations

from .openai_compat import OpenAICompatibleProvider


class QwenProvider(OpenAICompatibleProvider):
    name = "qwen"
    default_base = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    default_model = "qwen-plus"
