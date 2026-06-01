# SNACK

SNACK is a small runtime for packaging, scheduling, and running portable snack
tasks from a host CLI or agent.

The runtime exposes a stable `snack` command with JSON discovery endpoints so
any CLI can identify and use it:

```bash
snack capabilities --json
snack schema manifest --json
snack version --json
```

