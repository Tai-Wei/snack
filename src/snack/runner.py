"""Runtime execution for packaged snack archives."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping
from uuid import uuid4

from . import __version__
from .cache import compute_cache_key, get_or_create_venv
from .exceptions import SnackDependencyError, SnackParseError, SnackSecurityError
from .models import CycleReport, RunResult, SnackManifest
from .parser import parse_snack_md
from .reporter import generate_report
from .scheduler import is_due

EMIT_PREFIX = "__SNACK_EMIT__:"
EXIT_RUNTIME_ERROR = 1
EXIT_VALIDATION_ERROR = 2
EXIT_SECURITY_ERROR = 3
EXIT_DEPENDENCY_ERROR = 4
EXIT_TIMEOUT = 124


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _timestamp_for_filename(timestamp: datetime) -> str:
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    return timestamp.astimezone(timezone.utc).strftime("%Y-%m-%dT%H-%M-%SZ")


def _normalize_input_key(key: str) -> str:
    return key.upper().replace("-", "_").replace(".", "_")


def _safe_extract(zip_path: Path, destination: Path) -> None:
    destination_resolved = destination.resolve()
    with zipfile.ZipFile(zip_path, "r") as archive:
        for info in archive.infolist():
            name = info.filename
            if (
                name.startswith("/")
                or "\\" in name
                or ".." in Path(name).parts
                or (len(name) >= 2 and name[1] == ":")
            ):
                raise SnackSecurityError(f"Unsafe archive path: {name}")

            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise SnackSecurityError(f"Symlink entries are not allowed: {name}")

            target = (destination / name).resolve()
            if not target.is_relative_to(destination_resolved):
                raise SnackSecurityError(f"Archive entry escapes destination: {name}")

        archive.extractall(destination)


def _resolve_entry(unpacked_dir: Path, manifest: SnackManifest) -> Path:
    entry = (unpacked_dir / manifest.entry).resolve()
    root = unpacked_dir.resolve()
    if not entry.is_relative_to(root):
        raise SnackSecurityError(f"Entry path escapes snack root: {manifest.entry}")
    if not entry.is_file():
        raise FileNotFoundError(f"Entry script not found: {manifest.entry}")
    return entry


def _merged_input_env(manifest: SnackManifest, cli_inputs: Mapping[str, str] | None) -> dict[str, str]:
    merged: dict[str, str] = {}
    for key, value in manifest.inputs.items():
        merged[_normalize_input_key(str(key))] = str(value)

    for key, value in os.environ.items():
        if key.startswith("SNACK_INPUT_"):
            merged[key.removeprefix("SNACK_INPUT_")] = value

    for key, value in (cli_inputs or {}).items():
        merged[_normalize_input_key(str(key))] = str(value)

    return {f"SNACK_INPUT_{key}": value for key, value in merged.items()}


def _dependency_list(unpacked_dir: Path, manifest: SnackManifest) -> list[str]:
    deps = manifest.requires.get("dependencies", [])
    if deps is None:
        return []
    if not isinstance(deps, list):
        raise ValueError("requires.dependencies must be a list")
    return [str(dep) for dep in deps if str(dep).strip()]


def _llm_tier(manifest: SnackManifest) -> str:
    tier = manifest.requires.get("llm", "none")
    return str(tier or "none")


def _error_code_for_exception(exc: Exception) -> int:
    if isinstance(exc, SnackSecurityError):
        return EXIT_SECURITY_ERROR
    if isinstance(exc, SnackDependencyError):
        return EXIT_DEPENDENCY_ERROR
    if isinstance(exc, (SnackParseError, ValueError)):
        return EXIT_VALIDATION_ERROR
    return EXIT_RUNTIME_ERROR


def _runtime_root() -> Path:
    return Path(os.getenv("SNACK_RUNTIME_ROOT", Path(__file__).resolve().parents[2]))


def _python_for_snack(
    snack_path: Path,
    unpacked_dir: Path,
    manifest: SnackManifest,
    snacks_dir: Path | None,
) -> Path:
    requirements = unpacked_dir / "requirements.txt"
    dependencies = _dependency_list(unpacked_dir, manifest)
    has_dependencies = requirements.exists() or bool(dependencies)
    if not has_dependencies:
        return Path(sys.executable)

    cache_root = (snacks_dir or Path.cwd()) / ".snack-cache"
    deps_for_key = dependencies
    if requirements.exists():
        deps_for_key = dependencies + [requirements.read_text(encoding="utf-8")]
    cache_key = compute_cache_key(snack_path, deps_for_key, __version__)
    venv = get_or_create_venv(
        cache_root,
        cache_key,
        _runtime_root(),
        requirements=requirements if requirements.exists() else None,
        dependencies=dependencies,
    )
    return venv / "bin" / "python"


def _build_env(
    unpacked_dir: Path,
    output_path: Path,
    manifest: SnackManifest,
    cli_inputs: Mapping[str, str] | None,
) -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "SNACK_OUTPUT_PATH": str(output_path),
            "SNACK_CONTEXT_PATH": str(unpacked_dir / "context"),
            "SNACK_LLM_TIER": _llm_tier(manifest),
        }
    )
    env.update(_merged_input_env(manifest, cli_inputs))
    return env


def _parse_output(output_path: Path, stdout: str) -> Any:
    if output_path.exists():
        raw = output_path.read_text(encoding="utf-8").strip()
        if not raw:
            return None
        return json.loads(raw)

    emitted: Any = None
    for line in stdout.splitlines():
        if line.startswith(EMIT_PREFIX):
            emitted = json.loads(line[len(EMIT_PREFIX) :])
    if emitted is not None:
        return emitted
    return stdout.strip() or None


def _write_result(results_dir: Path, result: RunResult) -> Path:
    output_dir = results_dir / result.name
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / f"{_timestamp_for_filename(result.timestamp)}.json"
    output_path.write_text(json.dumps(result.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
    return output_path


def run_snack(
    snack_path: str | Path,
    results_dir: str | Path,
    tmp_dir: str | Path,
    *,
    snacks_dir: str | Path | None = None,
    inputs: Mapping[str, str] | None = None,
) -> RunResult:
    snack = Path(snack_path).resolve()
    results_root = Path(results_dir).resolve()
    tmp_root = Path(tmp_dir).resolve()
    tmp_root.mkdir(parents=True, exist_ok=True)

    timestamp = _utc_now()
    started = time.monotonic()
    fallback_name = snack.stem
    unpacked_dir = tmp_root / f"{fallback_name}-{uuid4().hex}"
    output_path = unpacked_dir / ".snack-output.json"

    manifest: SnackManifest | None = None
    try:
        unpacked_dir.mkdir(parents=True, exist_ok=False)
        _safe_extract(snack, unpacked_dir)
        manifest = parse_snack_md(unpacked_dir / "SNACK.md")
        entry = _resolve_entry(unpacked_dir, manifest)
        python_exe = _python_for_snack(
            snack,
            unpacked_dir,
            manifest,
            Path(snacks_dir).resolve() if snacks_dir else None,
        )
        env = _build_env(unpacked_dir, output_path, manifest, inputs)
        timeout = int(os.getenv("SNACK_TIMEOUT", "300"))
        completed = subprocess.run(
            [str(python_exe), str(entry)],
            cwd=unpacked_dir,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        duration = time.monotonic() - started
        name = manifest.name
        if completed.returncode != 0:
            result = RunResult(
                name=name,
                timestamp=timestamp,
                success=False,
                output=completed.stdout.strip() or None,
                error=completed.stderr.strip() or f"entry exited with code {completed.returncode}",
                duration=duration,
                error_code=EXIT_RUNTIME_ERROR,
            )
        else:
            result = RunResult(
                name=name,
                timestamp=timestamp,
                success=True,
                output=_parse_output(output_path, completed.stdout),
                duration=duration,
            )
    except subprocess.TimeoutExpired as exc:
        duration = time.monotonic() - started
        result = RunResult(
            name=manifest.name if manifest else fallback_name,
            timestamp=timestamp,
            success=False,
            output=(exc.stdout or "").strip() if isinstance(exc.stdout, str) else exc.stdout,
            error=f"entry timed out after {exc.timeout} seconds",
            duration=duration,
            error_code=EXIT_TIMEOUT,
        )
    except Exception as exc:
        duration = time.monotonic() - started
        result = RunResult(
            name=manifest.name if manifest else fallback_name,
            timestamp=timestamp,
            success=False,
            error=str(exc),
            duration=duration,
            error_code=_error_code_for_exception(exc),
        )
    finally:
        if unpacked_dir.exists():
            shutil.rmtree(unpacked_dir)

    _write_result(results_root, result)
    return result


def run_snack_by_name(
    snacks_dir: str | Path,
    name: str,
    inputs: Mapping[str, str] | None = None,
) -> RunResult:
    root = Path(snacks_dir)
    _ensure_work_dirs(root)
    snack_path = root / "images" / f"{name}.snack"
    if not snack_path.exists():
        raise FileNotFoundError(f"Snack image not found: {snack_path}")
    return run_snack(
        snack_path,
        root / "results",
        root / ".snack-tmp",
        snacks_dir=root,
        inputs=inputs,
    )


def run_cycle(snacks_dir: str | Path) -> CycleReport:
    root = Path(snacks_dir)
    _ensure_work_dirs(root)
    results: list[RunResult] = []
    for snack_path in sorted((root / "images").glob("*.snack")):
        try:
            manifest = _manifest_from_archive(snack_path, root / ".snack-tmp")
        except Exception:
            results.append(
                run_snack(
                    snack_path,
                    root / "results",
                    root / ".snack-tmp",
                    snacks_dir=root,
                )
            )
            continue
        if not is_due(manifest, root / "results"):
            continue
        results.append(
            run_snack(
                snack_path,
                root / "results",
                root / ".snack-tmp",
                snacks_dir=root,
            )
        )
    report = CycleReport(timestamp=_utc_now(), results=results)
    generate_report([result.to_dict() for result in results], root / "reports", timestamp=report.timestamp)
    return report


def _manifest_from_archive(snack_path: Path, tmp_dir: Path) -> SnackManifest:
    tmp_dir.mkdir(parents=True, exist_ok=True)
    unpacked_dir = tmp_dir / f"manifest-{snack_path.stem}-{uuid4().hex}"
    try:
        unpacked_dir.mkdir(parents=True, exist_ok=False)
        _safe_extract(snack_path, unpacked_dir)
        return parse_snack_md(unpacked_dir / "SNACK.md")
    finally:
        if unpacked_dir.exists():
            shutil.rmtree(unpacked_dir)


def _ensure_work_dirs(root: Path) -> None:
    for name in ("images", "results", "reports", ".snack-cache", ".snack-tmp"):
        (root / name).mkdir(parents=True, exist_ok=True)
