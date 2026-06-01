"""Cache utilities for snack dependency virtual environments."""

from __future__ import annotations

import fcntl
import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Optional, Sequence

from .exceptions import SnackDependencyError


def _normalize_dependency_list(deps: Optional[Sequence[str]]) -> list[str]:
    if not deps:
        return []

    normalized = sorted({str(dep).strip() for dep in deps if str(dep).strip()})
    return normalized


def _dependency_name(spec: str) -> str | None:
    line = spec.strip()
    if not line or line.startswith("#") or line.startswith("-"):
        return None
    line = line.split("#", 1)[0].strip()
    match = re.match(r"^([A-Za-z0-9_.-]+)", line)
    if not match:
        return None
    return match.group(1).lower().replace("_", "-").replace(".", "-")


def _requirement_names(requirements: Path | None) -> set[str]:
    if requirements is None or not requirements.exists():
        return set()
    names: set[str] = set()
    for line in requirements.read_text(encoding="utf-8").splitlines():
        name = _dependency_name(line)
        if name:
            names.add(name)
    return names


def _hash_file(path: Path) -> str:
    hasher = hashlib.sha256()
    data = path.read_bytes()
    hasher.update(data)
    return hasher.hexdigest()


def compute_cache_key(snack_path: str | os.PathLike, deps: Optional[Sequence[str]], runtime_version: str) -> str:
    """Compute a cache key for one snack/runtime/dependency set.

    The key includes runtime version, snack content hash and dependency list so
    that changes in any of these inputs create an isolated cache entry.
    """
    content_hash = _hash_file(Path(snack_path))
    deps_payload = ",".join(_normalize_dependency_list(deps))
    payload = "\n".join((str(runtime_version), content_hash, deps_payload))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _format_key_dir(cache_root: str | os.PathLike, cache_key: str) -> Path:
    root = Path(cache_root).resolve()
    venv_root = root / "venvs"
    venv_root.mkdir(parents=True, exist_ok=True)
    return venv_root / cache_key


def _run_uv_command(
    uv_path: str,
    args: list[str],
    *,
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    command = [uv_path] + args
    return subprocess.run(
        command,
        text=True,
        capture_output=True,
        check=check,
    )


def install_into_venv(
    venv_path: Path,
    runtime_root: Path,
    *,
    requirements: Optional[Path] = None,
    dependencies: Optional[Sequence[str]] = None,
    uv_path: str = "uv",
) -> None:
    """Install runtime and optional dependencies into a virtual environment."""
    python_path = venv_path / "bin" / "python"

    _run_uv_command(uv_path, ["pip", "install", "--python", str(python_path), "-e", str(runtime_root)])

    if requirements is not None and requirements.exists():
        _run_uv_command(uv_path, ["pip", "install", "--python", str(python_path), "-r", str(requirements)])

    requirement_names = _requirement_names(requirements)
    for dep in _normalize_dependency_list(dependencies):
        dep_name = _dependency_name(dep)
        if dep_name and dep_name in requirement_names:
            continue
        _run_uv_command(uv_path, ["pip", "install", "--python", str(python_path), dep])


def clear_cache(cache_root: str | os.PathLike) -> int:
    """Remove all cached virtual environment entries and return count removed."""
    cache = Path(cache_root)
    venvs = cache / "venvs"
    removed = 0
    if venvs.exists():
        removed = sum(1 for item in venvs.iterdir() if item.is_dir())
    if cache.exists():
        shutil.rmtree(cache)
    return removed


def _readable_ready(venv_dir: Path) -> bool:
    return (venv_dir / ".ready").is_file() and (venv_dir / "bin" / "python").is_file()


def _cleanup_building(building_dir: Path) -> None:
    if building_dir.exists():
        shutil.rmtree(building_dir)


def get_or_create_venv(
    cache_root: str | os.PathLike,
    cache_key: str,
    runtime_root: str | os.PathLike,
    *,
    requirements: Optional[Path] = None,
    dependencies: Optional[Sequence[str]] = None,
    uv_path: str = "uv",
) -> Path:
    """Return cached virtualenv path for key, creating it when needed.

    Uses a lock file and atomic rename from `<key>.building` to `<key>`.
    """
    venv_root = _format_key_dir(cache_root, cache_key)
    lock_path = venv_root.with_suffix(".lock")
    building_dir = venv_root.with_suffix(".building")
    runtime_path = Path(runtime_root)

    with lock_path.open("a+") as lock_file:
        fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
        try:
            if _readable_ready(venv_root):
                return venv_root

            if building_dir.exists():
                _cleanup_building(building_dir)
            if venv_root.exists() and not (venv_root / ".ready").is_file():
                _cleanup_building(venv_root)

            _run_uv_command(uv_path, ["venv", str(building_dir)])
            install_into_venv(
                building_dir,
                runtime_path,
                requirements=requirements,
                dependencies=dependencies,
                uv_path=uv_path,
            )

            (building_dir / ".ready").write_text("ready", encoding="utf-8")
            os.replace(building_dir, venv_root)
            return venv_root
        except Exception as exc:
            _cleanup_building(building_dir)
            if not (venv_root / ".ready").is_file():
                _cleanup_building(venv_root)
            raise SnackDependencyError(str(exc)) from exc
        finally:
            fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
