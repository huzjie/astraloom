# -*- coding: utf-8 -*-
"""Google Gemini Provider。"""
from __future__ import annotations

from typing import Dict, List

from .base import Provider


class GeminiProvider(Provider):
    name = "gemini"
    default_base = "https://generativelanguage.googleapis.com/v1beta"
    default_model = "gemini-2.0-flash"

    def __init__(self, api_key: str = "", base_url: str = "", model: str = "",
                 **kwargs) -> None:
        super().__init__(api_key=api_key, base_url=base_url or self.default_base,
                         model=model or self.default_model, **kwargs)

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        contents = []
        for m in messages:
            role = "model" if m.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": m.get("content", "")}]})
        url = f"{self.base_url.rstrip('/')}/models/{self.model}:generateContent?key={self.api_key}"
        payload = {"contents": contents}
        resp = self._http_json(url, payload, {})
        try:
            return resp["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError):
            return str(resp)
