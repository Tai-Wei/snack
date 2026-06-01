# 核心概念

## Runtime

SNACK runtime 就是 `snack` 命令。它同时提供给人阅读的命令，以及给宿主 CLI 使用
的机器可读 JSON 端点。

## 宿主 CLI 或 Agent Runner

用户入口始终是宿主 CLI、agent runner，或 `snack` runtime CLI 本身。宿主可以是
AI coding CLI、自动化工具、桌面 agent、CI job，或任何遵循 SNACK 命令协议的进程。

SNACK 不要求特定宿主。当前元数据有意保持通用，以便新的 CLI 能识别 runtime 并
调用同一组命令。

## Snack 源目录

snack 源目录包含 `SNACK.md` manifest、内部入口脚本、可选上下文文件和可选依赖文件。

默认脚手架如下：

```text
SNACK.md
context/
scripts/run.py
```

## Manifest

`SNACK.md` 包含 YAML frontmatter，用来命名 snack、指向入口脚本、声明调度和需求，
并可提供默认输入。

## 入口脚本

`entry` 路径是内部实现细节。它只会在 `.snack` 归档被解包到临时工作目录之后，由
SNACK runner 执行。runner 会设置输出、上下文、输入和 LLM 配置相关的环境变量。

## 归档

`snack pack` 会把源目录转换为 `images/<name>.snack` 归档。runner 在解包时会校验
归档路径，并拒绝不安全的条目。

## 工作目录

SNACK 工作目录包含 runtime 管理的文件夹：

```text
images/
results/
reports/
.snack-cache/
.snack-tmp/
```

`images/` 存放打包后的 snack。`results/` 存放每次运行的 JSON 结果。`reports/`
存放 run cycle 汇总。`.snack-cache/` 存放依赖虚拟环境。`.snack-tmp/` 用于临时解包。

## 调度

如果 manifest 中存在 `schedule`，它必须是有效的 cron 表达式。`snack run` 会运行
到期的 snack。`snack run --once NAME` 会绕过调度，立即运行指定 snack。

## SDK

snack 入口脚本可以导入 `snack.sdk` helper，用来读取输入、定位上下文目录、输出 JSON
结果，以及调用宿主配置好的 LLM CLI。

