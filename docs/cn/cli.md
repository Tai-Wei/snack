# CLI 参考

runtime 命令是 `snack`。

## Discovery

```bash
snack capabilities --json
snack schema manifest --json
snack version --json
```

这些命令是宿主 CLI 的稳定集成点。自动化场景应使用 JSON 模式。

## 创建

```bash
snack init NAME [--dir DIR]
```

创建 snack 源码脚手架，包含 `SNACK.md`、`scripts/run.py` 和 `context/` 目录。

## 打包

```bash
snack pack FOLDER [--output DIR] [--json]
```

把 snack 源目录打包成 `<output>/<name>.snack`。如果未提供 `--output`，runtime 会写入
`images/`。

## 列表

```bash
snack list [SNACKS_DIR] [--json]
```

列出 `SNACKS_DIR/images` 下的 `.snack` 归档。

## 运行

```bash
snack run [SNACKS_DIR] [--json]
snack run --once NAME [SNACKS_DIR] [--input key=value] [--json]
```

`snack run` 基于 schedule 运行到期 snack。`--once` 会立即运行一个 snack，并绕过调度。

runtime 输出写入：

```text
SNACKS_DIR/results/
SNACKS_DIR/reports/
```

## 缓存

```bash
snack cache clear [SNACKS_DIR]
```

删除 `SNACKS_DIR/.snack-cache` 下缓存的依赖虚拟环境。

## 退出码

- `0`：成功
- `1`：运行时错误
- `2`：校验错误
- `3`：安全错误
- `4`：依赖错误
- `124`：超时

使用 `--json` 时，支持 JSON 输出的命令会以结构化 JSON 返回错误。

