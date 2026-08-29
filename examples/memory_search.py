# -*- coding: utf-8 -*-
"""示例：语义记忆与检索。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from astraloom.orchestrator import Orchestrator

orch = Orchestrator()
orch.semantic.store_fact("g1", "智能运维平台应包含监控、告警、日志、巡检四大模块", importance=0.9)
hits = orch.semantic.keyword_search("监控")
for h in hits:
    print("命中：", h.get("content"))
orch.close()
