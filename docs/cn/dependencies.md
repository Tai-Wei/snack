# 依赖策略

每个 snack 都可以声明并安装自己的 Python 依赖。依赖属于 snack 包，不属于全局用户
环境。

## 声明方式

可以使用以下任一方式，也可以同时使用：

```yaml
requires:
  dependencies:
    - requests>=2.32
    - rich
```

```text
# requirements.txt
requests==2.32.3
```

`requirements.txt` 必须位于 snack 源目录内部，这样才会被包含进 `.snack` 归档。

## 安装流程

如果 snack 没有 `requirements.txt`，也没有 `requires.dependencies`，它会使用当前
Python 解释器运行。

如果存在依赖，runner 会：

1. 为该 snack 创建或复用一个缓存虚拟环境。
2. 把 SNACK runtime 安装进该环境。
3. 如果存在 `requirements.txt`，先安装其中的依赖。
4. 安装 manifest 中声明、且没有被 `requirements.txt` 同名覆盖的依赖。
5. 使用缓存环境中的 Python 执行内部 `entry` 脚本。

当同一个包同时出现在 `requirements.txt` 和 `requires.dependencies` 中时，
`requirements.txt` 优先。这让 snack 可以在 requirements 中精确 pin 版本，同时在
manifest 中保留简短依赖摘要。

## 缓存身份

缓存 key 包含：

- SNACK runtime 版本。
- 打包后的 snack 内容。
- Manifest 依赖列表。
- 存在时的 `requirements.txt` 内容。

修改 snack 内容、依赖声明或 runtime 版本都会创建新的缓存条目。

## 隔离

依赖环境存储在 `.snack-cache/venvs/` 下，由 runtime 管理，不应由入口脚本修改。

入口脚本应该导入已声明依赖并执行任务逻辑，不应在执行期间安装包。

## 失败行为

依赖准备失败会返回退出码 `4`，并记录为失败的运行结果。需要重建本地依赖环境时可以
使用：

```bash
snack cache clear [SNACKS_DIR]
```

