"""Core datamodels for snacks and run reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class SnackManifest:
    """Parsed representation of one ``SNACK.md`` frontmatter."""

    name: str
    version: str
    entry: str
    description: Optional[str] = None
    schedule: Optional[str] = None
    requires: Dict[str, Any] = field(default_factory=dict)
    inputs: Dict[str, str] = field(default_factory=dict)
    provenance: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class RunResult:
    """Single snack run result."""

    name: str
    timestamp: datetime
    success: bool
    output: Optional[Any] = None
    error: Optional[str] = None
    duration: float = 0.0
    error_code: Optional[int] = None

    def to_dict(self) -> Dict[str, Any]:
        timestamp = self.timestamp
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        return {
            "name": self.name,
            "timestamp": timestamp.astimezone(timezone.utc).isoformat(),
            "success": self.success,
            "output": self.output,
            "error": self.error,
            "duration": self.duration,
            "error_code": self.error_code,
        }


@dataclass(frozen=True)
class CycleReport:
    """Run cycle summary."""

    timestamp: datetime
    results: List[RunResult]
    stats: Dict[str, int] = field(init=False)

    def __post_init__(self) -> None:
        object.__setattr__(
            self,
            "stats",
            {
                "total": len(self.results),
                "succeeded": sum(1 for result in self.results if result.success),
                "failed": sum(1 for result in self.results if not result.success),
            },
        )

    def to_dict(self) -> Dict[str, Any]:
        timestamp = self.timestamp
        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=timezone.utc)
        return {
            "timestamp": timestamp.astimezone(timezone.utc).isoformat(),
            "results": [result.to_dict() for result in self.results],
            "stats": self.stats,
        }
