"""Core datamodels for snacks and run reports."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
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
