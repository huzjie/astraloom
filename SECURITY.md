# 安全策略

## 报告漏洞

如发现安全漏洞，请通过 GitHub 私有安全通告（Security Advisory）提交，不要公开 Issue。

## 内置安全机制

astraloom 内置以下安全机制：

- **拒绝式默认策略引擎**：`security/policy.py`，未知动作默认拒绝
- **追加式审计日志**：`security/audit.py`，JSONL 格式，全程可追溯
- **API Key 不入库**：Provider 密钥通过环境变量注入，不落盘到数据库

## 建议

- 生产环境请通过环境变量注入密钥，切勿硬编码到配置文件
- 定期轮换 API Key
