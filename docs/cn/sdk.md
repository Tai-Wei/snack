# SDK 参考

snack 入口脚本可以使用 `snack.sdk` helper。SDK 有意保持很小，使 snack 能在不同宿主
之间保持可移植。

## 输出结果

```python
from snack.sdk import emit

emit({"message": "hello"})
```

如果设置了 `SNACK_OUTPUT_PATH`，`emit` 会把 JSON 写到该文件。否则它会向 stdout 打印
带 runtime 前缀的 JSON 行。

## 读取输入

```python
from snack.sdk import get_input

name = get_input("user-name", "SNACK")
```

`get_input` 读取规范化后的 `SNACK_INPUT_*` 变量。key 会被大写，并把 `-` 或 `.` 转换成
`_`。

## 读取上下文

```python
from snack.sdk import get_context_path

context_dir = get_context_path()
```

runner 会把 `SNACK_CONTEXT_PATH` 设置为解包后 runtime 工作区中的 `context/` 目录。

## 调用 LLM CLI

```python
from snack.sdk import llm

answer = llm("Summarize the context files.")
```

当 `SNACK_LLM_TIER=none` 时，LLM 访问被禁用。如果启用，宿主必须提供以下命令配置之一：

- `SNACK_LLM_COMMAND_JSON`：JSON 字符串列表，可使用 `{prompt}`、`{system}` 和
  `{model}` 占位符。
- `SNACK_LLM_ADAPTER`：内置 adapter 名称，例如 `codex`、`claude` 或
  `generic-prompt-flag`。
- `SNACK_LLM_CLI`：与内置或通用 adapter 配合使用的 CLI 可执行文件名。
- `SNACK_LLM_MODEL`：可选模型占位符值。

SDK 返回配置命令的 stdout。如果命令不可用、被禁用、配置错误或执行失败，会抛出
snack 专用异常。

