"""Scheduler helpers for deciding whether a snack should run."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

from croniter import croniter


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _extract_field(obj: Any, *keys: str, default: Any = None) -> Any:
    for key in keys:
        if hasattr(obj, key):
            return getattr(obj, key)
        if isinstance(obj, dict) and key in obj:
            return obj[key]
    return default


def _parse_iso_filename(filename: str) -> Optional[datetime]:
    stem = Path(filename).stem
    candidates = (
        "%Y-%m-%dT%H-%M-%SZ",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%dT%H-%M-%S%z",
        "%Y-%m-%dT%H:%M:%S%z",
        "%Y-%m-%dT%H-%M-%SZ%z",
        "%Y-%m-%dT%H:%M:%S.%f%z",
        "%Y-%m-%dT%H:%M:%S.%fZ",
    )

    for pattern in candidates:
        try:
            dt = datetime.strptime(stem, pattern)
            if dt.tzinfo is None:
                return dt.replace(tzinfo=timezone.utc)
            return dt.astimezone(timezone.utc)
        except ValueError:
            pass
    return None


def get_last_run_time(snack_name: str, results_dir: str | Path) -> Optional[datetime]:
    """Return latest run time based on result filename timestamps."""
    results_root = Path(results_dir) / str(snack_name)
    if not results_root.is_dir():
        return None

    latest: Optional[datetime] = None
    for item in results_root.iterdir():
        if not item.is_file() or item.suffix.lower() != ".json":
            continue
        parsed = _parse_iso_filename(item.name)
        if parsed is None:
            continue
        if latest is None or parsed > latest:
            latest = parsed
    return latest


def is_due(manifest: Any, results_dir: str | Path, now: Optional[datetime] = None) -> bool:
    schedule = _extract_field(manifest, "schedule")
    if schedule is None:
        return False

    name = _extract_field(manifest, "name")
    if not name:
        raise ValueError("manifest must provide name")

    last_run_time = get_last_run_time(name, results_dir)
    if last_run_time is None:
        return True

    cron = croniter(schedule, last_run_time)
    next_time = cron.get_next(datetime)
    current = now or _utc_now()
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    else:
        current = current.astimezone(timezone.utc)

    return current >= next_time
