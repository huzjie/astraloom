# -*- coding: utf-8 -*-
"""智谱 GLM Provider。"""
from __future__ import annotations

from .openai_compat import OpenAICompatibleProvider


class GLMProvider(OpenAICompatibleProvider):
    name = "glm"
    default_base = "https://open.bigmodel.cn/api/paas/v4"
    default_model = "glm-4-flash"
