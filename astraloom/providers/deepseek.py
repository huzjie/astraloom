# -*- coding: utf-8 -*-
"""DeepSeek 深度求索 Provider。"""
from __future__ import annotations

from .openai_compat import OpenAICompatibleProvider


class DeepSeekProvider(OpenAICompatibleProvider):
    name = "deepseek"
    default_base = "https://api.deepseek.com/v1"
    default_model = "deepseek-chat"
