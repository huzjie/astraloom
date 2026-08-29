# -*- coding: utf-8 -*-
"""示例：启动纯标准库控制面（无需 FastAPI）。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from astraloom.api.stdlib_server import StdlibServer
from astraloom.orchestrator import Orchestrator

orch = Orchestrator()
orch.add_default_team()
server = StdlibServer(orch, host="0.0.0.0", port=8000)
print("控制面启动于 http://localhost:8000")
server.serve_forever()
