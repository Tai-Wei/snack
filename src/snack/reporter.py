"""Helpers for cycle summary reporting."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping


def _format_timestamp(ts: datetime) -> str:
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.astimezone(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")


def _coerce_result(item: Any) -> dict[str, Any]:
    if isinstance(item, Mapping):
        return dict(item)
    if hasattr(item, "__dict__"):
        return {k: v for k, v in vars(item).items() if not k.startswith("_")}
    raise TypeError(f"Unsupported result type: {type(item)!r}")


def generate_report(results: Iterable[Any], reports_dir: str | Path, timestamp: datetime | None = None) -> Path:
    reports_root = Path(reports_dir)
    reports_root.mkdir(parents=True, exist_ok=True)
    ts = timestamp or datetime.now(timezone.utc)
    payload_time = _format_timestamp(ts)
    result_list = [_coerce_result(item) for item in results]

    success_count = sum(1 for item in result_list if item.get("success", False))
    fail_count = max(len(result_list) - success_count, 0)

    payload = {
        "timestamp": payload_time,
        "results": result_list,
        "summary": {
            "total": len(result_list),
            "success_count": success_count,
            "failure_count": fail_count,
        },
    }
    output = reports_root / f"{payload_time}.json"
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return output
