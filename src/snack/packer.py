"""Utilities for packaging snack source directories into ``.snack`` files."""

from __future__ import annotations

import zipfile
from pathlib import Path

from .parser import parse_snack_md


def pack(source_dir: str | Path, output_dir: str | Path | None = None) -> Path:
    """Create a ``.snack`` archive from a snack source directory."""

    source_path = Path(source_dir)
    manifest = parse_snack_md(source_path / "SNACK.md")

    output_dir_path = Path(output_dir) if output_dir is not None else Path("images")
    output_dir_path.mkdir(parents=True, exist_ok=True)
    output_path = output_dir_path / f"{manifest.name}.snack"

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in source_path.rglob("*"):
            if file_path.is_dir():
                continue
            relative = file_path.relative_to(source_path)
            zf.write(file_path, arcname=str(relative))

    return output_path
