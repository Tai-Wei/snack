# 开发指南

## 设置

在 `upload/` 下执行：

```bash
uv run --extra dev pytest
uv run snack --help
```

包名是 `snack-runtime`，console script 是 `snack`。

## 项目结构

```text
src/snack/
  cli.py          命令行接口
  protocol.py     机器可读 discovery 元数据
  parser.py       SNACK.md 解析和校验
  packer.py       .snack 归档构建
  runner.py       归档解包和执行
  cache.py        依赖虚拟环境缓存
  sdk.py          入口脚本 helper
tests/
examples/
docs/
```

## 常用检查

```bash
uv run --extra dev pytest
git diff --check
```

写文档前，应对照 `src/snack/protocol.py`、`src/snack/cli.py` 中的 Click 命令，以及测试
来确认行为。

## 示例流程

```bash
uv run snack init hello --dir /tmp/snack-work
uv run snack pack /tmp/snack-work/hello --output /tmp/snack-work/images
uv run snack run --once hello /tmp/snack-work --json
```

## 兼容性说明

- 项目支持 Python 3.10 及更新版本。
- CLI 协议是宿主集成的公开接口。
- 内部模块可能比 CLI 协议变化得更快。

