# Provider 配置

## 内置 Provider

| Provider | 说明 | 默认端点 |
|----------|------|----------|
| mock | 离线确定性输出（默认） | 无 |
| openai | OpenAI 兼容 | api.openai.com |
| anthropic | Claude | api.anthropic.com |
| gemini | Google Gemini | generativelanguage.googleapis.com |
| deepseek | 深度求索 | api.deepseek.com |
| qwen | 通义千问 | dashscope.aliyuncs.com |
| kimi | 月之暗面 | api.moonshot.cn |
| glm | 智谱 | open.bigmodel.cn |
| ollama | 本地 | localhost:11434 |

## 配置方式

```bash
export ASTRALOOM__PROVIDERS__DEFAULT=deepseek
export ASTRALOOM__PROVIDERS__DEEPSEEK__API_KEY=sk-xxx
```

或在 `config.json` 中写 `providers.default`。密钥务必走环境变量，勿硬编码。
