# -*- coding: utf-8 -*-
"""月之暗面 Kimi Provider。"""
from __future__ import annotations

from .openai_compat import OpenAICompatibleProvider


class KimiProvider(OpenAICompatibleProvider):
    name = "kimi"
    default_base = "https://api.moonshot.cn/v1"
    default_model = "moonshot-v1-8k"
