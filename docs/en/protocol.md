# Host Protocol

SNACK exposes a command-line protocol so host CLIs can identify, inspect, and
run snacks without importing Python internals.

## Discovery Commands

```bash
snack capabilities --json
snack schema manifest --json
snack version --json
```

Hosts should prefer JSON output for automation.

## Capability Payload

`snack capabilities --json` returns:

- runtime name and version.
- manifest schema version.
- supported commands.
- runtime-managed directory names.
- environment variables used by entry scripts.
- exit code meanings.

## Manifest Schema

`snack schema manifest --json` returns a JSON Schema for `SNACK.md`
frontmatter. Hosts can use it to validate manifests before packaging or before
presenting snack metadata to users.

## Runtime Directories

The runtime uses these directory names inside a work directory:

- `images`: packaged `.snack` files.
- `results`: per-snack run results.
- `reports`: run-cycle reports.
- `.snack-cache`: dependency virtual environments.
- `.snack-tmp`: temporary extraction workspace.

## Entry Environment

The runner may set:

- `SNACK_OUTPUT_PATH`
- `SNACK_CONTEXT_PATH`
- `SNACK_LLM_TIER`
- `SNACK_LLM_COMMAND_JSON`
- `SNACK_LLM_ADAPTER`
- `SNACK_LLM_CLI`
- `SNACK_LLM_MODEL`
- `SNACK_INPUT_*`

Entry scripts should treat these variables as the runtime boundary.

## Result Shape

Run results contain:

- `name`
- `timestamp`
- `success`
- `output`
- `error`
- `duration`
- `error_code`

Run cycles contain a timestamp, result list, and aggregate stats.

## Security Boundary

The runner validates archive paths before extraction and rejects absolute paths,
parent-directory traversal, Windows drive paths, backslash paths, and symlink
entries.

