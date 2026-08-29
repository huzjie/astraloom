"""Provider 测试。"""
from astraloom.providers import get_provider, available


def test_available():
    assert "mock" in available()
    assert "deepseek" in available()


def test_get_provider_fallback():
    p = get_provider("nonexistent")
    assert p.name == "mock"


def test_mock_complete():
    p = get_provider("mock")
    assert p.complete("总结一下")


def test_provider_instances():
    for name in ["deepseek", "qwen", "kimi", "glm", "ollama", "anthropic", "gemini"]:
        p = get_provider(name, {"api_key": "x"})
        assert p.name == name
