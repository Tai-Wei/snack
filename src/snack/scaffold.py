"""Scaffolding helpers for creating new snacks."""

from __future__ import annotations

from pathlib import Path
from typing import Union


SNACK_MD_TEMPLATE = """---
name: {name}
version: 0.1.0
entry: scripts/run.py
"""

RUN_SCRIPT_TEMPLATE = '''"""Default run script for a new snack."""
from pathlib import Path


def main() -> None:
    print(f"Hello from {name}!")


if __name__ == "__main__":
    main()
'''


def init_snack(name: str, target_dir: Union[str, Path, None] = None) -> Path:
    """Create a snack scaffold at ``target_dir / name``.

    The scaffold includes:
    - ``SNACK.md``
    - ``scripts/run.py``
    - ``context/`` directory
    """

    if not name.strip():
        raise ValueError("Snack name must not be empty")

    base_dir = Path(".") if target_dir is None else Path(target_dir)
    root = base_dir / name
    snack_md = root / "SNACK.md"
    scripts = root / "scripts"
    context = root / "context"

    scripts.mkdir(parents=True, exist_ok=True)
    context.mkdir(parents=True, exist_ok=True)
    script_path = scripts / "run.py"
    if not snack_md.exists():
        snack_md.write_text(SNACK_MD_TEMPLATE.format(name=name), encoding="utf-8")
    if not script_path.exists():
        script_path.write_text(
            RUN_SCRIPT_TEMPLATE.format(name=name), encoding="utf-8"
        )

    return root
