# 协作拓扑

astraloom 内置 5 种协作拓扑，通过 `collaboration.default_topology` 配置：

| 拓扑 | 说明 | 适用场景 |
|------|------|----------|
| sequential | 顺序执行 | 步骤间有依赖的串行任务 |
| parallel | 并发执行 | 相互独立的可并行任务 |
| hierarchical | 规划者-执行者两级 | 需要统一规划的任务 |
| debate | 多方观点辩论 | 需要多角度论证的决策 |
| reducer | 多执行者产出归并 | 需要汇总多方产出的场景 |

```python
from astraloom.collaboration import Topology
t = Topology("debate")
results = t.run(tasks, agents, executor)
```
