# astraloom

> **长时程多智能体协作平台** —— 让多个 AI 智能体跨越会话、跨越小时甚至数天，围绕一个长期目标持续协作、共享记忆、断点续跑，啃下单个智能体难以完成的高难度问题。

[![License](https://img.shields.io/badge/License-Apache--2.0-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)

---

## 为什么需要 astraloom？

2026-08-29，OpenAI 被曝筹备名为 **Astra** 的新模型系列，核心能力是**多智能体长期协作**——用一支"数字团队"持续协作数小时乃至数天，去解决单次对话、单个 Agent 都啃不动的高难度问题（大型项目推进、复杂数学求解等）。

**astraloom** 把这一范式落地为**可直接部署、可扩展、可审计**的开源平台：

- 🎯 **长期目标分解**：递归拆成目标树（规则 + LLM 双模式）
- 🧠 **持久共享记忆**：情景 / 语义 / 程序三类记忆，跨会话跨智能体共享
- 🔁 **断点续跑**：随时保存检查点，中断后从断点恢复
- 🤝 **多智能体协作**：角色系统 + 5 种拓扑 + 交接 + 共识 + 审查
- 📡 **9 家 LLM Provider**：OpenAI / Anthropic / Gemini / DeepSeek / Qwen / Kimi / GLM / Ollama / Mock
- 📦 **完整工程化**：FastAPI + 纯标准库控制面、CLI、Python/TS 双 SDK、React 控制台、Docker/K8s/Helm/CI/CodeQL

内核**纯 Python 标准库零第三方运行时依赖**，`mock` 模式**完全离线可跑**。

## 快速开始

```bash
git clone https://github.com/huzjie/astraloom.git
cd astraloom

# 离线自检（无需任何 API Key）
python -m astraloom doctor

# 运行一个长期目标
python -m astraloom run "为团队搭建一套智能运维平台"

# 启动控制面
python -m astraloom serve --host 0.0.0.0 --port 8000
```

## Python SDK

```python
from astraloom.sdk import Astraloom
a = Astraloom()
result = a.run("打造一个智能运维平台")
print(a.report())
a.close()
```

## 接入真实大模型

```bash
export ASTRALOOM__PROVIDERS__DEFAULT=deepseek
export ASTRALOOM__PROVIDERS__DEEPSEEK__API_KEY=sk-xxx
python -m astraloom run "分析竞品并产出调研报告"
```

## 文档

详见 [`docs/`](docs/)，含架构设计、核心概念、协作拓扑、记忆系统、检查点续跑、Provider 配置、REST API、部署指南。

## 许可证

[Apache License 2.0](LICENSE) · Copyright 2026 huzjie
