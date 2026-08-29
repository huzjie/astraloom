# 贡献指南

感谢你对 astraloom 的关注！欢迎通过 Issue 和 Pull Request 参与贡献。

## 开发流程

1. Fork 本仓库并克隆到本地
2. 创建特性分支：`git checkout -b feat/my-feature`
3. 编写代码与测试
4. 运行自检：`python -m astraloom doctor`
5. 提交并推送，发起 Pull Request

## 代码风格

- 遵循 PEP 8
- 核心模块保持**纯 Python 标准库零第三方依赖**
- 新增 Provider 请继承 `providers.base.Provider`
- 新增测试放在 `tests/` 目录，文件名以 `test_` 开头
