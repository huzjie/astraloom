# -*- coding: utf-8 -*-
"""本地 Ollama Provider（默认本机 11434 端口）。"""
from __future__ import annotations

from .openai_compat import OpenAICompatibleProvider


class OllamaProvider(OpenAICompatibleProvider):
    name = "ollama"
    default_base = "http://localhost:11434/v1"
    default_model = "llama3.1"
