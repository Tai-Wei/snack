# 快速开始

本指南基于本地源码目录。项目需要 Python 3.10 或更新版本，并需要 `uv`。

## 检查运行时

在仓库的 `upload/` 目录下执行：

```bash
uv run snack version --json
uv run snack capabilities --json
uv run snack schema manifest --json
```

这些端点既面向人，也面向宿主 CLI。它们让宿主无需依赖某个专用集成，就能发现并
使用 SNACK runtime。

## 创建 Snack

```bash
uv run snack init hello --dir workspace
```

这会创建：

```text
workspace/hello/
  SNACK.md
  context/
  scripts/run.py
```

`scripts/run.py` 是 snack 的内部入口脚本。用户不应该直接调用它。应通过 runtime
打包和运行 snack，这样 runner 才能提供输入、输出路径、上下文路径、依赖准备和
调度行为。

## 打包并运行

```bash
uv run snack pack workspace/hello --output workspace/images
uv run snack list workspace --json
uv run snack run --once hello workspace --json
```

运行时会把执行结果写入 `workspace/results/`。普通 run cycle 还会在
`workspace/reports/` 下写入汇总报告。

## 添加输入

输入可以在 `SNACK.md` 中声明，并在运行时覆盖：

```bash
uv run snack run --once hello workspace --input name=SNACK --json
```

入口脚本通过 `SNACK_INPUT_*` 环境变量接收输入。例如
`--input user-name=Ada` 会变成 `SNACK_INPUT_USER_NAME`。

## 添加依赖

在 `SNACK.md` 中声明依赖：

```yaml
requires:
  llm: none
  dependencies:
    - requests>=2.32
```

也可以在 snack 源目录中添加 `requirements.txt`。优先级和缓存行为见
[依赖策略](dependencies.md)。

