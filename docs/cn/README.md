# SNACK 文档

SNACK 是一个通用运行时，用来打包、调度并运行可移植的 `.snack` 任务归档。
它面向宿主 CLI 或 agent runner，通过稳定的命令行协议集成。

SNACK 不绑定任何特定宿主。任何 CLI 都可以通过
`snack capabilities --json` 发现运行时能力，读取 manifest schema，打包
snack 源目录，并在受控环境中运行到期任务。

## 指南

- [快速开始](getting-started.md)
- [核心概念](concepts.md)
- [Manifest 参考](manifest.md)
- [CLI 参考](cli.md)
- [SDK 参考](sdk.md)
- [依赖策略](dependencies.md)
- [宿主协议](protocol.md)
- [开发指南](development.md)
- [排错指南](troubleshooting.md)

## 核心模型

一个 snack 是包含 `SNACK.md` manifest 和内部入口脚本的源目录。用户和宿主工具
通过 CLI 与 SNACK 交互。内部 `entry` 文件不是用户直接执行的入口；它只会在
snack 被打包、解包、校验并准备好运行环境之后，由 runner 执行。

每个 snack 都可以声明自己的 Python 依赖。运行时会在需要时把这些依赖安装到隔离
的缓存虚拟环境中，并在 snack 内容和依赖输入匹配时复用该环境。

