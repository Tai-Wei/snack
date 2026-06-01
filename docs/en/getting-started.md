# Getting Started

This guide uses the local source checkout. The project requires Python 3.10 or
newer and `uv`.

## Check the Runtime

From the repository's `upload/` directory:

```bash
uv run snack version --json
uv run snack capabilities --json
uv run snack schema manifest --json
```

These endpoints are intended for host CLIs as well as humans. They make the
runtime discoverable without relying on host-specific integrations.

## Create a Snack

```bash
uv run snack init hello --dir workspace
```

This creates:

```text
workspace/hello/
  SNACK.md
  context/
  scripts/run.py
```

`scripts/run.py` is the snack's internal entry script. Users should not call it
directly. Package and run the snack through the runtime so the runner can
provide inputs, output paths, context paths, dependency setup, and scheduling
behavior.

## Package and Run

```bash
uv run snack pack workspace/hello --output workspace/images
uv run snack list workspace --json
uv run snack run --once hello workspace --json
```

The runtime writes execution results under `workspace/results/`. A normal run
cycle also writes a summary report under `workspace/reports/`.

## Add Inputs

Inputs can be declared in `SNACK.md` and overridden at runtime:

```bash
uv run snack run --once hello workspace --input name=SNACK --json
```

The entry script receives inputs through environment variables named
`SNACK_INPUT_*`. For example, `--input user-name=Ada` becomes
`SNACK_INPUT_USER_NAME`.

## Add Dependencies

Declare dependencies in `SNACK.md`:

```yaml
requires:
  llm: none
  dependencies:
    - requests>=2.32
```

Or add a `requirements.txt` file inside the snack source directory. See
[Dependency policy](dependencies.md) for precedence and cache behavior.

