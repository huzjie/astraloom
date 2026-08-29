# -*- coding: utf-8 -*-
"""OpenAI 兼容 Provider（覆盖 OpenAI / DeepSeek / Qwen / Kimi / GLM / Ollama 等）。"""
from __future__ import annotations

from typing import Dict, List

from .base import Provider


class OpenAICompatibleProvider(Provider):
    """调用 OpenAI 兼容的 /v1/chat/completions 端点。"""

    name = "openai"
    default_base = "https://api.openai.com/v1"
    default_model = "gpt-4o-mini"

    def __init__(self, api_key: str = "", base_url: str = "", model: str = "",
                 **kwargs) -> None:
        super().__init__(api_key=api_key, base_url=base_url or self.default_base,
                         model=model or self.default_model, **kwargs)

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        url = self.base_url.rstrip("/") + "/chat/completions"
        payload = {"model": self.model, "messages": messages,
                   "temperature": kwargs.get("temperature", 0.3)}
        headers = {"Authorization": "Bearer " + self.api_key}
        resp = self._http_json(url, payload, headers)
        try:
            return resp["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            return str(resp)
