# -*- coding: utf-8 -*-
"""示例：从检查点恢复一个长时程目标。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from astraloom.sdk import Astraloom

a = Astraloom()
goal = a.create_goal("持续运营智能运维平台")
# 首次运行会自动保存检查点
a.run("持续运营智能运维平台")
# 模拟中断后恢复
state = a.resume(goal.goal_id)
print("恢复状态：", state)
a.close()
