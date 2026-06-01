# Troubleshooting

## `SNACK.md not found`

Run `snack pack` against the snack source directory, not against its parent.
The source directory must contain `SNACK.md`.

## `SNACK.md must contain YAML frontmatter block`

The manifest must start with a YAML frontmatter block:

```markdown
---
name: example
version: 0.1.0
entry: scripts/run.py
---
```

## Invalid Cron Expression

`schedule` must be a valid cron expression. Quote cron expressions in YAML when
they contain `*`.

```yaml
schedule: "*/15 * * * *"
```

## Entry Script Not Found

Check that `entry` points to a file included in the snack source directory.
The path must stay inside the snack root.

## Unsafe Archive Path

The runner rejects archives with unsafe paths or symlink entries. Rebuild the
archive with `snack pack` from a clean snack source directory.

## Dependency Error

Dependency setup failures return exit code `4`. Verify dependency names,
version specifiers, and any `requirements.txt` file included in the snack.

You can rebuild local dependency environments with:

```bash
snack cache clear [SNACKS_DIR]
```

## LLM Disabled

If `requires.llm` is `none`, `snack.sdk.llm()` raises an error. Set an LLM tier
in the manifest and provide a host command configuration before calling `llm()`.

## No JSON Output

Use `snack.sdk.emit()` or write JSON to `SNACK_OUTPUT_PATH`. If neither is used,
the runner falls back to captured stdout.

## Timeout

The runner uses `SNACK_TIMEOUT` seconds for entry execution and returns exit
code `124` on timeout. The default timeout is 300 seconds.

