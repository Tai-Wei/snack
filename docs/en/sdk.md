# SDK Reference

Snack entry scripts may use `snack.sdk` helpers. The SDK is intentionally small
so snacks can remain portable across hosts.

## Emit Output

```python
from snack.sdk import emit

emit({"message": "hello"})
```

If `SNACK_OUTPUT_PATH` is set, `emit` writes JSON to that file. Otherwise it
prints a runtime-prefixed JSON line to stdout.

## Read Inputs

```python
from snack.sdk import get_input

name = get_input("user-name", "SNACK")
```

`get_input` reads normalized `SNACK_INPUT_*` variables. Keys are uppercased and
`-` or `.` are converted to `_`.

## Read Context

```python
from snack.sdk import get_context_path

context_dir = get_context_path()
```

The runner sets `SNACK_CONTEXT_PATH` to the snack's `context/` directory inside
the unpacked runtime workspace.

## Call an LLM CLI

```python
from snack.sdk import llm

answer = llm("Summarize the context files.")
```

LLM access is disabled when `SNACK_LLM_TIER=none`. If enabled, the host must
provide one of these command configurations:

- `SNACK_LLM_COMMAND_JSON`: JSON list of command arguments with `{prompt}`,
  `{system}`, and `{model}` placeholders.
- `SNACK_LLM_ADAPTER`: built-in adapter name such as `codex`, `claude`, or
  `generic-prompt-flag`.
- `SNACK_LLM_CLI`: CLI executable name used with a built-in or generic adapter.
- `SNACK_LLM_MODEL`: optional model placeholder value.

The SDK returns stdout from the configured command and raises a snack-specific
exception if the command is unavailable, disabled, misconfigured, or fails.

