# Dependency Policy

Each snack can declare and install its own Python dependencies. Dependencies
belong to the snack package, not to a global user environment.

## Declaration

Use either or both mechanisms:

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

`requirements.txt` must live inside the snack source directory so it is included
in the `.snack` archive.

## Installation

If a snack has no `requirements.txt` and no `requires.dependencies`, it runs
with the current Python interpreter.

If dependencies are present, the runner:

1. Creates or reuses a cached virtual environment for that snack.
2. Installs the SNACK runtime into the environment.
3. Installs `requirements.txt` when present.
4. Installs manifest dependencies that are not already named in
   `requirements.txt`.
5. Executes the internal `entry` script with the cached environment's Python.

`requirements.txt` takes priority when the same package is also listed in
`requires.dependencies`. This lets a snack pin exact versions while keeping a
short dependency summary in the manifest.

## Cache Identity

The cache key includes:

- SNACK runtime version.
- Packaged snack content.
- Manifest dependency list.
- `requirements.txt` content when present.

Changing snack content, dependency declarations, or runtime version creates a
new cache entry.

## Isolation

Dependency environments are stored under `.snack-cache/venvs/`. They are
runtime-managed and should not be edited by entry scripts.

Entry scripts should import declared dependencies and run their task logic.
They should not install packages at execution time.

## Failure Behavior

Dependency setup failures return exit code `4` and are recorded as failed run
results. Use:

```bash
snack cache clear [SNACKS_DIR]
```

to remove cached environments when local cache state needs to be rebuilt.

