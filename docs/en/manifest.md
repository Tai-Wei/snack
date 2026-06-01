# Manifest Reference

Every snack source directory must contain a `SNACK.md` file with YAML
frontmatter.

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

Optional human-readable documentation for the snack.
```

## Required Fields

- `name`: non-empty snack name. The packaged archive is named `<name>.snack`.
- `version`: non-empty version string or value.
- `entry`: non-empty path to the internal Python entry script.

The `entry` path must resolve inside the unpacked snack root. The runner rejects
paths that escape the snack directory.

## Optional Fields

- `description`: short human-readable description.
- `schedule`: cron expression used by `snack run`.
- `requires`: runtime requirements.
- `inputs`: default input values exposed as `SNACK_INPUT_*`.
- `provenance`: optional metadata for authorship or source tracking.

Unknown manifest keys may be accepted by schema-compatible hosts, but the
current runtime only consumes the fields documented here.

## Requirements

`requires.llm` controls the LLM access tier exposed to the entry script through
`SNACK_LLM_TIER`.

Allowed values are:

- `none`
- `small`
- `medium`
- `large`

`requires.dependencies` is a list of Python package specifiers to install for
this snack. See [Dependency policy](dependencies.md).

`requires.tools` is metadata for host tools. The current runtime exposes the
field through schema discovery but does not install external tools.

## Inputs

Inputs are converted to environment variables by uppercasing the key and
replacing `-` and `.` with `_`.

```yaml
inputs:
  user-name: Ada
```

The entry script receives:

```text
SNACK_INPUT_USER_NAME=Ada
```

Runtime `--input key=value` overrides manifest defaults.

