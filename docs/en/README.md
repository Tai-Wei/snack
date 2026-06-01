# SNACK Documentation

SNACK is a generic runtime for portable tasks packaged as `.snack` archives.
It is designed to be driven by a host CLI or agent runner through a stable
command-line protocol.

SNACK is not tied to a specific host. Any CLI can discover the runtime with
`snack capabilities --json`, inspect the manifest schema, package snack source
folders, and run due snacks in a controlled environment.

## Guides

- [Getting started](getting-started.md)
- [Concepts](concepts.md)
- [Manifest reference](manifest.md)
- [CLI reference](cli.md)
- [SDK reference](sdk.md)
- [Dependency policy](dependencies.md)
- [Host protocol](protocol.md)
- [Development](development.md)
- [Troubleshooting](troubleshooting.md)

## Core Model

A snack is a source directory with a `SNACK.md` manifest and an internal entry
script. Users and host tools interact with SNACK through the CLI. The internal
`entry` file is executed only by the runner after the snack has been packaged,
extracted, validated, and prepared.

Each snack may declare its own Python dependencies. The runtime installs those
dependencies into an isolated cached virtual environment when needed, then
reuses that environment for matching snack content and dependency inputs.

