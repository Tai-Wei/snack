# SNACK

[English](README.md) | [中文文档](docs/cn/README.md)

SNACK 是一个通用 CLI runtime，用来从任何兼容的宿主 CLI 或 agent runner 中打包、
调度并运行可移植任务。

一个 snack 会被打包成 `.snack` 归档，其中包含 `SNACK.md` manifest 和内部 Python
入口脚本。用户不直接调用内部 `entry`。宿主调用 `snack` runtime，由 runner 在受控
环境中执行入口脚本，并负责输入、上下文、输出捕获、调度和依赖准备。

## 特性

- 为宿主 CLI 提供稳定的 JSON discovery 端点。
- 从源目录构建可移植 `.snack` 归档。
- 支持 cron 调度运行和一次性运行。
- 支持每个 snack 声明依赖，并使用隔离的缓存环境。
- 提供小型 SDK，用于输入、上下文路径、JSON 输出和宿主提供的 LLM 调用。
- 宿主中立协议，不绑定某一个 AI CLI。

## 快速开始

SNACK 需要 Python 3.10 或更新版本，并需要 `uv`。

在本仓库的 `upload/` 目录下执行：

```bash
uv run snack version --json
uv run snack capabilities --json
uv run snack schema manifest --json
```

创建、打包并运行一个 snack：

```bash
uv run snack init hello --dir workspace
uv run snack pack workspace/hello --output workspace/images
uv run snack list workspace --json
uv run snack run --once hello workspace --json
```

运行测试：

```bash
uv run --extra dev pytest
```

## Manifest

每个 snack 源目录都包含一个 `SNACK.md` 文件：

```markdown
---
name: hello-world
version: 0.1.0
description: Minimal SNACK example.
entry: scripts/run.py
requires:
  llm: none
  dependencies: []
---

# Hello World
```

`entry` 路径是 snack 包内部实现细节。它只会在归档完成解包和校验之后，由 runner 执行。

完整字段见 [Manifest 参考](docs/cn/manifest.md)。

## 依赖策略

每个 snack 都可以通过 `SNACK.md` 中的 `requires.dependencies` 或随包携带的
`requirements.txt` 声明自己的依赖。存在依赖时，SNACK 会为该 snack 创建或复用一个
缓存虚拟环境，并使用该环境中的 Python 执行入口脚本。

当同一个包同时出现在 manifest 和 `requirements.txt` 中时，`requirements.txt` 优先。
细节见 [依赖策略](docs/cn/dependencies.md)。

## 宿主 CLI 集成

公开集成接口是 `snack` 命令：

```bash
snack capabilities --json
snack schema manifest --json
snack version --json
snack pack FOLDER --json
snack run [SNACKS_DIR] --json
snack run --once NAME [SNACKS_DIR] --json
```

宿主工具应使用 JSON 端点，而不是导入 runtime 内部模块。见
[宿主协议](docs/cn/protocol.md)。

## 文档

- [快速开始](docs/cn/getting-started.md)
- [核心概念](docs/cn/concepts.md)
- [Manifest 参考](docs/cn/manifest.md)
- [CLI 参考](docs/cn/cli.md)
- [SDK 参考](docs/cn/sdk.md)
- [依赖策略](docs/cn/dependencies.md)
- [宿主协议](docs/cn/protocol.md)
- [开发指南](docs/cn/development.md)
- [排错指南](docs/cn/troubleshooting.md)

英文文档位于 [docs/en](docs/en/README.md)。

## 项目状态

SNACK 当前处于 alpha 阶段。CLI discovery 协议是宿主集成的预期边界。内部 Python
模块可能比 CLI 协议变化得更快。

## License

Apache-2.0。见 [LICENSE](LICENSE)。
