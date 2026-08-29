# -*- coding: utf-8 -*-
"""配置加载（纯标准库零依赖）：JSON 文件 + ASTRALOOM_* 环境变量覆盖。

环境变量用 ``__`` 表示层级，例如 ``ASTRALOOM__SERVER__PORT=9000`` 覆盖
``cfg["server"]["port"]``。值自动推断类型（int/float/bool/str）。
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, Optional

from .errors import ConfigError

ENV_PREFIX = "ASTRALOOM"

DEFAULTS: Dict[str, Any] = {
    "server": {"host": "0.0.0.0", "port": 8000},
    "scheduler": {"max_workers": 4, "poll_interval_s": 1.0, "queue_dir": "data/queue"},
    "memory": {
        "backend": "sqlite",
        "db_path": "data/astraloom.db",
        "checkpoint_dir": "data/checkpoints",
        "embedding_size": 64,
    },
    "collaboration": {"default_topology": "sequential", "max_debate_rounds": 3, "consensus_threshold": 0.6},
    "goals": {"max_depth": 5, "max_subgoals": 12},
    "security": {"default_deny": True, "audit_log": "data/audit.jsonl"},
    "providers": {"default": "mock"},
    "logging": {"level": "INFO"},
}


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """递归合并两个 dict，override 覆盖 base。"""
    out = dict(base)
    for k, v in override.items():
        if k in out and isinstance(out[k], dict) and isinstance(v, dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _coerce(value: str) -> Any:
    """把字符串推断为 int / float / bool / None / str。"""
    s = value.strip()
    if s.lower() in ("true", "yes", "1"):
        return True
    if s.lower() in ("false", "no", "0"):
        return False
    if s.lower() in ("null", "none", ""):
        return None
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    return value


def _apply_env(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """应用 ASTRALOOM__A__B=value 形式的覆盖。"""
    for key, value in os.environ.items():
        if not key.startswith(ENV_PREFIX + "__"):
            continue
        parts = key[len(ENV_PREFIX) + 2:].lower().split("__")
        if not parts:
            continue
        node = cfg
        for part in parts[:-1]:
            node = node.setdefault(part, {})
            if not isinstance(node, dict):
                node = {}
        node[parts[-1]] = _coerce(value)
    return cfg


def load_config(path: Optional[str] = None) -> Dict[str, Any]:
    """加载配置：默认值 <- JSON 文件 <- 环境变量。"""
    cfg = json.loads(json.dumps(DEFAULTS))
    if path:
        p = Path(path)
        if not p.exists():
            raise ConfigError(f"config file not found: {path}")
        try:
            with open(p, "r", encoding="utf-8") as f:
                user = json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigError(f"invalid JSON config: {e}") from e
        cfg = _deep_merge(cfg, user)
    return _apply_env(cfg)
