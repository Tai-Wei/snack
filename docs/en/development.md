# Development

## Setup

From `upload/`:

```bash
uv run --extra dev pytest
uv run snack --help
```

The package is installed as `snack-runtime`, and the console script is `snack`.

## Project Layout

```text
src/snack/
  cli.py          command-line interface
  protocol.py     machine-readable discovery metadata
  parser.py       SNACK.md parser and validation
  packer.py       .snack archive builder
  runner.py       archive extraction and execution
  cache.py        dependency virtualenv cache
  sdk.py          helpers for entry scripts
tests/
examples/
docs/
```

## Useful Checks

```bash
uv run --extra dev pytest
git diff --check
```

Before documenting behavior, verify it against `src/snack/protocol.py`, the
Click commands in `src/snack/cli.py`, and the tests.

## Example Workflow

```bash
uv run snack init hello --dir /tmp/snack-work
uv run snack pack /tmp/snack-work/hello --output /tmp/snack-work/images
uv run snack run --once hello /tmp/snack-work --json
```

## Compatibility Notes

- The project supports Python 3.10 and newer.
- The CLI protocol is the public integration surface for hosts.
- Internal modules may change faster than the CLI protocol.

