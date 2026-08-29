# 核心概念

## 长期目标（Goal）

一个需要持续协作才能完成的高难度目标，可递归拆分为子目标树。每个目标有状态（pending / in_progress / blocked / review / completed / failed）与进度（0~1）。

## 智能体（Agent）

具备角色、Provider、记忆与工具的执行单元。默认团队包含 5 种角色：

- **planner** 规划者：拆解目标、分派任务
- **executor** 执行者：完成任务产出
- **reviewer** 审查者：把关质量
- **researcher** 研究员：调研与检索
- **critic** 质疑者：寻找反例与盲区

## 记忆（Memory）

三类持久记忆，跨会话跨智能体共享：

- **情景记忆**：谁在何时做了什么
- **语义记忆**：可检索的知识与结论
- **程序记忆**：可复用的"怎么做"工作流

## 检查点（Checkpoint）

长时程任务的快照，保存目标树与运行状态，用于断点续跑。

## 协作拓扑（Topology）

智能体组织方式：sequential / parallel / hierarchical / debate / reducer。
