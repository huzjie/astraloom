# -*- coding: utf-8 -*-
"""Anthropic Claude Provider。"""
from __future__ import annotations

from typing import Dict, List

from .base import Provider


class AnthropicProvider(Provider):
    name = "anthropic"
    default_base = "https://api.anthropic.com/v1/messages"
    default_model = "claude-sonnet-4-20250514"

    def __init__(self, api_key: str = "", base_url: str = "", model: str = "",
                 **kwargs) -> None:
        super().__init__(api_key=api_key, base_url=base_url or self.default_base,
                         model=model or self.default_model, **kwargs)

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        system = "\n".join(m.get("content", "") for m in messages if m.get("role") == "system")
        turns = [m for m in messages if m.get("role") != "system"]
        payload = {
            "model": self.model,
            "max_tokens": kwargs.get("max_tokens", 1024),
            "messages": turns,
        }
        if system:
            payload["system"] = system
        headers = {"x-api-key": self.api_key, "anthropic-version": "2023-06-01"}
        resp = self._http_json(self.base_url, payload, headers)
        try:
            return "".join(b.get("text", "") for b in resp.get("content", []))
        except Exception:
            return str(resp)
