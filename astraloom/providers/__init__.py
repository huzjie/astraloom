# -*- coding: utf-8 -*-
"""LLM Provider 适配层。"""
from .base import Provider
from .mock import MockProvider
from .openai_compat import OpenAICompatibleProvider
from .anthropic import AnthropicProvider
from .gemini import GeminiProvider
from .deepseek import DeepSeekProvider
from .qwen import QwenProvider
from .kimi import KimiProvider
from .glm import GLMProvider
from .ollama import OllamaProvider

_REGISTRY = {
    "mock": MockProvider,
    "openai": OpenAICompatibleProvider,
    "anthropic": AnthropicProvider,
    "gemini": GeminiProvider,
    "deepseek": DeepSeekProvider,
    "qwen": QwenProvider,
    "kimi": KimiProvider,
    "glm": GLMProvider,
    "ollama": OllamaProvider,
}


def get_provider(name: str, config: dict = None):
    """按名称实例化 Provider，未知名称回退 mock。"""
    cls = _REGISTRY.get(name.lower())
    if cls is None:
        return MockProvider()
    return cls(**(config or {}))


def available() -> list:
    return sorted(_REGISTRY.keys())


__all__ = ["Provider", "MockProvider", "OpenAICompatibleProvider", "AnthropicProvider",
           "GeminiProvider", "DeepSeekProvider", "QwenProvider", "KimiProvider",
           "GLMProvider", "OllamaProvider", "get_provider", "available"]
