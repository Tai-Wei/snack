import zipfile
from pathlib import Path

import pytest

from snack.exceptions import SnackParseError
from snack.packer import pack


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "demo-snack"


def test_pack_valid_snack(tmp_path: Path) -> None:
    source_dir = FIXTURES_DIR / "valid"
    output_dir = tmp_path / "images"
    output_path = pack(source_dir, output_dir)

    assert output_path.exists()
    assert output_path.name == "demo-valid.snack"
    assert output_path.parent == output_dir

    with zipfile.ZipFile(output_path, "r") as zf:
        namelist = set(zf.namelist())
        assert "SNACK.md" in namelist
        assert "scripts/run.py" in namelist


def test_pack_raises_on_invalid_manifest(tmp_path: Path) -> None:
    source_dir = FIXTURES_DIR / "invalid-missing-required"
    with pytest.raises(SnackParseError):
        pack(source_dir, tmp_path)
