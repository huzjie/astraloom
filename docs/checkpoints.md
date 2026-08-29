# 检查点与断点续跑

长时程任务的核心是**随时可中断、随时可恢复**。

## 保存

```python
state = orch.checkpoints.save(goal_id, {"goal": goal.to_dict(), "status": "in_progress"})
```

## 恢复

```python
restored = orch.resume(goal_id)   # 自动取最近检查点
```

检查点持久化到存储后端，进程重启、机器重启后依然可恢复。
