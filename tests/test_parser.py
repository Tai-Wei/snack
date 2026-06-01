from pathlib import Path

import pytest

from snack.exceptions import SnackParseError
from snack.parser import parse_snack_md


FIXTURES_DIR = Path(__file__).parent / "fixtures" / "demo-snack"


def _fixture(name: str) -> Path:
    return FIXTURES_DIR / name / "SNACK.md"


def test_parse_snack_md_required_fields() -> None:
    manifest = parse_snack_md(_fixture("valid"))
    assert manifest.name == "demo-valid"
    assert manifest.version == "0.1.0"
    assert manifest.entry == "scripts/run.py"
    assert manifest.schedule == "*/15 * * * *"
    assert manifest.description == "demo snack"


def test_parse_snack_md_directory_input() -> None:
    manifest = parse_snack_md(FIXTURES_DIR / "valid")
    assert manifest.name == "demo-valid"


def test_parse_snack_md_missing_required_fields() -> None:
    with pytest.raises(SnackParseError):
        parse_snack_md(_fixture("invalid-missing-required"))


def test_parse_snack_md_invalid_cron() -> None:
    with pytest.raises(SnackParseError):
        parse_snack_md(_fixture("invalid-cron"))
