# -*- coding: utf-8 -*-
"""示例：创建并执行一个长期目标。"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from astraloom.sdk import Astraloom

a = Astraloom()
goal = a.create_goal("为团队搭建一套智能运维平台",
                     "覆盖监控、告警、日志、自动化巡检四大模块")
print("已创建目标：", goal.goal_id, goal.title)
result = a.run("为团队搭建一套智能运维平台")
print(result)
print(a.report())
a.close()
