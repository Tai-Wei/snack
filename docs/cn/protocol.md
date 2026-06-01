# 宿主协议

SNACK 暴露命令行协议，使宿主 CLI 可以识别、检查并运行 snack，而不需要导入 Python
内部模块。

## Discovery 命令

```bash
snack capabilities --json
snack schema manifest --json
snack version --json
```

宿主自动化应优先使用 JSON 输出。

## Capability Payload

`snack capabilities --json` 返回：

- runtime 名称和版本。
- manifest schema 版本。
- 支持的命令。
- runtime 管理的目录名。
- 入口脚本使用的环境变量。
- 退出码含义。

## Manifest Schema

`snack schema manifest --json` 返回 `SNACK.md` frontmatter 的 JSON Schema。宿主可以
在打包前或展示 snack 元数据前使用它校验 manifest。

## Runtime 目录

runtime 在工作目录中使用以下目录名：

- `images`：打包后的 `.snack` 文件。
- `results`：每个 snack 的运行结果。
- `reports`：run cycle 报告。
- `.snack-cache`：依赖虚拟环境。
- `.snack-tmp`：临时解包工作区。

## Entry 环境变量

runner 可能设置：

- `SNACK_OUTPUT_PATH`
- `SNACK_CONTEXT_PATH`
- `SNACK_LLM_TIER`
- `SNACK_LLM_COMMAND_JSON`
- `SNACK_LLM_ADAPTER`
- `SNACK_LLM_CLI`
- `SNACK_LLM_MODEL`
- `SNACK_INPUT_*`

入口脚本应把这些变量视为 runtime 边界。

## Result Shape

运行结果包含：

- `name`
- `timestamp`
- `success`
- `output`
- `error`
- `duration`
- `error_code`

run cycle 包含时间戳、结果列表和聚合统计。

## 安全边界

runner 会在解包前校验归档路径，并拒绝绝对路径、父目录穿越、Windows 盘符路径、反斜杠
路径和符号链接条目。

