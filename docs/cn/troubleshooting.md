# 排错指南

## `SNACK.md not found`

请对 snack 源目录运行 `snack pack`，而不是对它的父目录运行。源目录必须包含
`SNACK.md`。

## `SNACK.md must contain YAML frontmatter block`

manifest 必须以 YAML frontmatter 开头：

```markdown
---
name: example
version: 0.1.0
entry: scripts/run.py
---
```

## Cron 表达式无效

`schedule` 必须是有效的 cron 表达式。当表达式包含 `*` 时，应在 YAML 中加引号。

```yaml
schedule: "*/15 * * * *"
```

## 找不到入口脚本

检查 `entry` 是否指向 snack 源目录中包含的文件。该路径必须留在 snack 根目录内部。

## 归档路径不安全

runner 会拒绝包含不安全路径或符号链接条目的归档。请从干净的 snack 源目录重新执行
`snack pack`。

## 依赖错误

依赖准备失败会返回退出码 `4`。请检查依赖名称、版本 specifier，以及 snack 中包含的
`requirements.txt`。

可以用以下命令重建本地依赖环境：

```bash
snack cache clear [SNACKS_DIR]
```

## LLM 被禁用

如果 `requires.llm` 是 `none`，`snack.sdk.llm()` 会抛出错误。调用 `llm()` 前，需要在
manifest 中设置 LLM tier，并由宿主提供命令配置。

## 没有 JSON 输出

使用 `snack.sdk.emit()`，或把 JSON 写入 `SNACK_OUTPUT_PATH`。如果两者都没有使用，
runner 会回退到捕获 stdout。

## 超时

runner 使用 `SNACK_TIMEOUT` 秒作为入口执行超时时间，超时后返回退出码 `124`。默认
超时时间为 300 秒。

