# astraloom

> **长时程多智能体协作平台** —— 让多个 AI 智能体跨越会话、跨越小时甚至数天，围绕一个长期目标持续协作、共享记忆、断点续跑，啃下单个智能体难以完成的高难度问题。

[![License](https://img.shields.io/badge/License-Apache--2.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

---

## 为什么需要 astraloom？

2026-08-29，OpenAI 被曝正在筹备一个名为 **Astra** 的全新模型系列，核心能力是**支持多个智能体进行长期协作**，去解决单次对话、单个智能体都啃不动的高难度问题（大型项目推进、复杂数学求解等）。这与「一次性把任务交给一个 Agent 跑一轮」的传统范式截然不同——**真正的难题需要一支"数字团队"持续协作数小时、数天，并且能在中断后从断点继续**。

**astraloom** 把这一范式落地为一个**可直接部署、可扩展、可审计**的开源平台：

- 🎯 **长期目标分解**：把宏大目标递归拆解成可执行的目标树（规则 + LLM 双模式）
- 🧠 **持久共享记忆**：情景 / 语义 / 程序三类记忆，跨会话、跨智能体共享
- 🔁 **断点续跑**：任意时刻保存检查点，崩溃或中断后从断点恢复
- 🤝 **多智能体协作**：角色系统 + 5 种协作拓扑 + 交接协议 + 共识引擎 + 审查者
- 📡 **9 家 LLM Provider**：OpenAI / Anthropic / Gemini / DeepSeek / Qwen / Kimi / GLM / Ollama / Mock
- 📦 **完整工程化**：FastAPI + 纯标准库控制面、CLI、Python/TS 双 SDK、React 深色控制台、Docker/K8s/Helm/CI/CodeQL

内核**纯 Python 标准库零第三方运行时依赖**，`mock` Provider 下**完全离线可跑**。

## 核心能力一览

| 模块 | 说明 |
|------|------|
| `goals` | 长期目标树、规则/LLM 双模式分解、工时估算 |
| `memory` | 情景/语义/程序记忆 + 零依赖向量化 + 检查点/续跑 |
| `agents` | Agent 基类（ReAct 循环）、5 种角色、注册中心、生命周期状态机 |
| `collaboration` | 5 种拓扑、任务交接、共识引擎、审查者、协作会话 |
| `scheduler` | 持久任务队列、Worker、指数退避重试、调度器 |
| `progress` | 进度追踪、事件账本、Markdown/JSON/HTML 报告 |
| `providers` | 9 家 LLM Provider 适配层（纯标准库 HTTP） |
| `security` | 拒绝式默认策略引擎、追加式审计日志 |
| `observability` | 指标（Prometheus 导出）+ W3C Trace Context |

## 快速开始

### 安装

```bash
git clone https://github.com/huzjie/astraloom.git
cd astraloom

# 内核零依赖，直接可用；如需 FastAPI 控制面再装可选依赖
pip install -e .            # 可选
pip install -r requirements.txt   # 可选（fastapi + uvicorn）
```

### 离线自检（无需任何 API Key）

```bash
python -m astraloom doctor
```

### 运行一个长期目标

```bash
python -m astraloom run "为团队搭建一套智能运维平台" \
    --description "覆盖监控、告警、日志、自动化巡检四大模块"
```

默认使用 `mock` Provider，完全离线即可端到端跑通目标分解 → 智能体协作 → 审查 → 检查点全流程。

### 启动控制面

```bash
python -m astraloom serve --host 0.0.0.0 --port 8000
```

- 健康检查：`GET /healthz`
- 进度摘要：`GET /api/v1/summary`
- 目标列表：`GET /api/v1/goals`
- 进度报告：`GET /api/v1/report`
- 指标：`GET /metrics`（Prometheus 文本）

### Python SDK

```python
from astraloom.sdk import Astraloom

a = Astraloom()                       # 自动装配默认协作团队
goal = a.create_goal("打造一个智能运维平台")
result = a.run("打造一个智能运维平台")
print(a.report())
a.close()
```

### 接入真实大模型

```bash
# 通过环境变量覆盖默认 Provider 与密钥
export ASTRALOOM__PROVIDERS__DEFAULT=deepseek
export ASTRALOOM__PROVIDERS__DEEPSEEK__API_KEY=sk-xxx
python -m astraloom run "分析竞品并产出调研报告"
```

## 目录结构

```
astraloom/
├── goals/            # 长期目标分解与估算
├── memory/           # 持久共享记忆 + 检查点
├── agents/           # 智能体 + 角色 + 生命周期
├── collaboration/    # 协作拓扑 / 交接 / 共识 / 审查
├── scheduler/        # 持久队列 / Worker / 重试
├── progress/         # 进度追踪与报告
├── providers/        # 9 家 LLM Provider
├── security/         # 策略引擎 + 审计
├── observability/    # 指标 + 追踪
├── storage/          # SQLite / 内存存储
├── api/              # FastAPI + 纯标准库控制面
├── orchestrator.py   # 编排器（协作闭环心脏）
├── sdk.py            # 高层 Python SDK
└── cli.py            # 命令行工具
web/                  # React 深色控制台
sdk/                  # TypeScript SDK
deploy/               # K8s / Helm
docs/                 # 详细文档
examples/             # 示例
tests/                # 单元测试
```

## 文档

详见 [`docs/`](docs/)：

- [架构设计](docs/architecture.md)
- [核心概念](docs/concepts.md)
- [协作拓扑](docs/topologies.md)
- [记忆系统](docs/memory.md)
- [检查点与续跑](docs/checkpoints.md)
- [Provider 配置](docs/providers.md)
- [REST API](docs/api.md)
- [部署指南](docs/deployment.md)

## 许可证

[Apache License 2.0](LICENSE) · Copyright 2026 huzjie
