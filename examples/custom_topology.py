# -*- coding: utf-8 -*-
"""示例：切换协作拓扑。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from astraloom.collaboration.topology import Topology, DEBATE
from astraloom.orchestrator import Orchestrator

orch = Orchestrator()
orch.add_default_team()
orch.topology = Topology(DEBATE)

goal = orch.create_goal("选择一个技术方案")
result = orch.run_goal(goal)
print("拓扑：", orch.topology.name)
print(result)
orch.close()
