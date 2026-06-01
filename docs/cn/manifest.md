# Manifest 参考

每个 snack 源目录都必须包含一个带 YAML frontmatter 的 `SNACK.md` 文件。

```markdown
---
name: hello-world
version: 0.1.0
description: Minimal SNACK example.
entry: scripts/run.py
schedule: "*/30 * * * *"
requires:
  llm: none
  tools: []
  dependencies: []
inputs:
  name: SNACK
provenance:
  author: example
---

# Hello World

这里可以写面向人的 snack 说明。
```

## 必填字段

- `name`：非空 snack 名称。打包后的归档名为 `<name>.snack`。
- `version`：非空版本字符串或值。
- `entry`：指向内部 Python 入口脚本的非空路径。

`entry` 路径必须解析到解包后的 snack 根目录内部。runner 会拒绝逃逸出 snack 目录的
路径。

## 可选字段

- `description`：简短的人类可读描述。
- `schedule`：供 `snack run` 使用的 cron 表达式。
- `requires`：运行需求。
- `inputs`：默认输入值，会暴露为 `SNACK_INPUT_*`。
- `provenance`：作者、来源等可选元数据。

兼容 schema 的宿主可能接受未知 manifest 字段，但当前 runtime 只消费本文档列出的
字段。

## Requirements

`requires.llm` 控制通过 `SNACK_LLM_TIER` 暴露给入口脚本的 LLM 访问等级。

允许值为：

- `none`
- `small`
- `medium`
- `large`

`requires.dependencies` 是此 snack 需要安装的 Python 包 specifier 列表。见
[依赖策略](dependencies.md)。

`requires.tools` 是给宿主工具使用的元数据。当前 runtime 会通过 schema discovery
暴露该字段，但不会安装外部工具。

## Inputs

输入 key 会被转换成环境变量：大写，并把 `-` 和 `.` 替换为 `_`。

```yaml
inputs:
  user-name: Ada
```

入口脚本会收到：

```text
SNACK_INPUT_USER_NAME=Ada
```

运行时传入的 `--input key=value` 会覆盖 manifest 默认值。

