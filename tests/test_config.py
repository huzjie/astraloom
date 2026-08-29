"""配置加载测试。"""
import os

from astraloom.config import load_config


def test_defaults():
    cfg = load_config(None)
    assert cfg["server"]["port"] == 8000
    assert cfg["providers"]["default"] == "mock"


def test_env_override():
    os.environ["ASTRALOOM__SERVER__PORT"] = "9999"
    try:
        cfg = load_config(None)
        assert cfg["server"]["port"] == 9999
    finally:
        del os.environ["ASTRALOOM__SERVER__PORT"]
