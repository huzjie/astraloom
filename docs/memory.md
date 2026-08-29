# 记忆系统

## 三类记忆

- **情景记忆（EpisodicMemory）**：记录事件时间线，供上下文回放
- **语义记忆（SemanticMemory）**：支持关键词与向量近邻双路检索
- **程序记忆（ProceduralMemory）**：沉淀可复用的工作流

## 零依赖向量化

`HasherEmbedder` 使用字符 n-gram 哈希实现稀疏向量，无需安装任何向量库即可做相似度检索。

```python
from astraloom.memory.embedding import HasherEmbedder
e = HasherEmbedder()
print(e.similarity("智能运维平台", "运维监控系统"))
```
