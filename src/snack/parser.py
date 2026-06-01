"""Parsing utilities for ``SNACK.md`` manifests."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Dict

import yaml
from croniter import croniter, CroniterBadCronError

from .exceptions import SnackParseError
from .models import SnackManifest


_FRONTMATTER_RE = re.compile(
    r"^---\s*\n(?P<frontmatter>.*?)\n---\s*(\n.*)?\Z", re.DOTALL
)


def _validate_required_fields(data: Dict[str, Any]) -> None:
    required = ("name", "version", "entry")
    for key in required:
        if key not in data or data[key] is None:
            raise SnackParseError(f"Missing required field: {key}")
        if key in {"name", "entry"} and (
            not isinstance(data[key], str) or not data[key].strip()
        ):
            raise SnackParseError(f"Field '{key}' must be a non-empty string")
        if key == "version" and not str(data[key]).strip():
            raise SnackParseError(f"Field '{key}' must be a non-empty value")


def _coerce_optional_string(value: Any, field_name: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise SnackParseError(f"Field '{field_name}' must be a string")
    text = value.strip()
    return text or None


def _validate_schedule(schedule: Any) -> str | None:
    schedule_value = _coerce_optional_string(schedule, "schedule")
    if schedule_value is None:
        return None

    try:
        croniter(schedule_value)
    except CroniterBadCronError as exc:
        raise SnackParseError(f"Invalid cron expression: {schedule_value}") from exc
    except Exception as exc:
        raise SnackParseError(f"Invalid cron expression: {schedule_value}") from exc

    return schedule_value


def parse_snack_md(snack_md_path: str | Path) -> SnackManifest:
    """Parse and validate a `SNACK.md` file.

    Args:
        snack_md_path: Path to SNACK.md.
    """

    snack_md = Path(snack_md_path)
    if snack_md.is_dir():
        snack_md = snack_md / "SNACK.md"

    if not snack_md.exists():
        raise SnackParseError(f"SNACK.md not found: {snack_md}")

    content = snack_md.read_text(encoding="utf-8")
    match = _FRONTMATTER_RE.match(content)
    if not match:
        raise SnackParseError("SNACK.md must contain YAML frontmatter block")

    frontmatter = match.group("frontmatter")
    try:
        data = yaml.safe_load(frontmatter) or {}
    except yaml.YAMLError as exc:
        raise SnackParseError(f"Invalid SNACK.md frontmatter: {exc}") from exc

    if not isinstance(data, dict):
        raise SnackParseError("SNACK.md frontmatter must be a YAML mapping")

    _validate_required_fields(data)
    schedule = _validate_schedule(data.get("schedule"))

    return SnackManifest(
        name=data["name"].strip(),
        version=str(data["version"]).strip(),
        description=_coerce_optional_string(data.get("description"), "description"),
        schedule=schedule,
        entry=data["entry"].strip(),
        requires=data.get("requires") if isinstance(data.get("requires"), dict) else {},
        inputs=data.get("inputs") if isinstance(data.get("inputs"), dict) else {},
        provenance=data.get("provenance") if isinstance(data.get("provenance"), dict) else {},
    )
