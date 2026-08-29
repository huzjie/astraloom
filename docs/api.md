# REST API

控制面默认监听 `:8000`。

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/healthz` | 健康检查 |
| GET | `/api/v1/summary` | 进度摘要 |
| GET | `/api/v1/goals` | 目标列表 |
| POST | `/api/v1/goals` | 创建目标 |
| POST | `/api/v1/goals/{id}/run` | 执行目标 |
| GET | `/api/v1/agents` | 智能体列表 |
| GET | `/api/v1/memory/search?q=` | 记忆检索 |
| GET | `/api/v1/report` | 进度报告 |
| GET | `/metrics` | Prometheus 指标 |
