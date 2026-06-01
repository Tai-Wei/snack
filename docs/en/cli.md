# CLI Reference

The runtime command is `snack`.

## Discovery

```bash
snack capabilities --json
snack schema manifest --json
snack version --json
```

These commands are stable integration points for host CLIs. Use JSON mode when
writing automation.

## Create

```bash
snack init NAME [--dir DIR]
```

Creates a snack source scaffold containing `SNACK.md`, `scripts/run.py`, and a
`context/` directory.

## Package

```bash
snack pack FOLDER [--output DIR] [--json]
```

Packages a snack source folder into `<output>/<name>.snack`. If `--output` is
not provided, the runtime writes to `images/`.

## List

```bash
snack list [SNACKS_DIR] [--json]
```

Lists `.snack` archives under `SNACKS_DIR/images`.

## Run

```bash
snack run [SNACKS_DIR] [--json]
snack run --once NAME [SNACKS_DIR] [--input key=value] [--json]
```

`snack run` executes due snacks based on their schedules. `--once` runs one
snack immediately and bypasses scheduling.

Runtime outputs are written under:

```text
SNACKS_DIR/results/
SNACKS_DIR/reports/
```

## Cache

```bash
snack cache clear [SNACKS_DIR]
```

Removes cached dependency virtual environments under `SNACKS_DIR/.snack-cache`.

## Exit Codes

- `0`: success
- `1`: runtime error
- `2`: validation error
- `3`: security error
- `4`: dependency error
- `124`: timeout

When `--json` is used, errors are emitted as structured JSON where the command
supports JSON output.

