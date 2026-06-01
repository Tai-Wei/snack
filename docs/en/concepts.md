# Concepts

## Runtime

The SNACK runtime is the `snack` command. It exposes human-readable commands and
machine-readable JSON endpoints so a host CLI can discover and use it.

## Host CLI or Agent Runner

The entry point for users is always a host CLI, agent runner, or the `snack`
runtime CLI itself. A host may be an AI coding CLI, automation tool, desktop
agent, CI job, or any other process that follows the SNACK command protocol.

SNACK does not require a specific host. Current metadata is intentionally
generic so new CLIs can identify the runtime and call the same commands.

## Snack Source Directory

A snack source directory contains a `SNACK.md` manifest, an internal entry
script, optional context files, and optional dependency files.

The default scaffold looks like this:

```text
SNACK.md
context/
scripts/run.py
```

## Manifest

`SNACK.md` contains YAML frontmatter that names the snack, points at the entry
script, declares schedule and requirements, and may provide default inputs.

## Entry Script

The `entry` path is internal. It is executed only by the SNACK runner after the
archive has been unpacked into a temporary working directory. The runner sets
environment variables for output, context, inputs, and LLM configuration.

## Archive

`snack pack` turns a source directory into an `images/<name>.snack` archive.
The runner validates archive paths during extraction and rejects unsafe entries.

## Work Directory

A SNACK work directory contains runtime-managed folders:

```text
images/
results/
reports/
.snack-cache/
.snack-tmp/
```

`images/` stores packaged snacks. `results/` stores per-run JSON result files.
`reports/` stores run-cycle summaries. `.snack-cache/` stores dependency
virtual environments. `.snack-tmp/` is used for temporary extraction.

## Scheduling

If `schedule` is present in the manifest, it must be a valid cron expression.
`snack run` runs due snacks. `snack run --once NAME` bypasses scheduling and
runs a specific snack immediately.

## SDK

Snack entry scripts may import `snack.sdk` helpers for reading inputs, finding
the context directory, emitting JSON output, and calling a configured LLM CLI.

