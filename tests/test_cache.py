import subprocess
from pathlib import Path

import pytest

from snack.cache import compute_cache_key, get_or_create_venv


def write_snack(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def test_compute_cache_key_is_stable_and_sensitive(tmp_path: Path) -> None:
    snack = write_snack(tmp_path / "sample.snack", "name: sample\n")
    deps = ["requests>=2.32", "beautifulsoup4"]

    first = compute_cache_key(snack, deps, runtime_version="0.0.1")
    second = compute_cache_key(snack, deps, runtime_version="0.0.1")
    assert first == second

    different_runtime = compute_cache_key(snack, deps, runtime_version="0.0.2")
    assert different_runtime != first

    write_snack(snack, "name: changed\n")
    changed = compute_cache_key(snack, deps, runtime_version="0.0.1")
    assert changed != first


def test_get_or_create_venv_reuses_ready_cache(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    cache_root = tmp_path / ".snack-cache"
    key = "abc123"
    venv_dir = cache_root / "venvs" / key
    (venv_dir / "bin").mkdir(parents=True)
    (venv_dir / "bin" / "python").write_text("#!/bin/sh\n", encoding="utf-8")
    (venv_dir / ".ready").write_text("ready", encoding="utf-8")
    called: list[list[str]] = []

    def fake_run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
        called.append(list(cmd))
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr("snack.cache._run_uv_command", fake_run)
    result = get_or_create_venv(cache_root, key, tmp_path / "runtime")
    assert result == venv_dir
    assert called == []


def test_get_or_create_venv_builds_staging_and_marks_ready(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    cache_root = tmp_path / ".snack-cache"
    runtime_root = tmp_path / "runtime"
    runtime_root.mkdir()
    key = "newkey"
    expected_venv = cache_root / "venvs" / key
    expected_building = cache_root / "venvs" / f"{key}.building"
    commands: list[list[str]] = []

    def fake_run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
        commands.append(list(cmd))
        if cmd[:3] == ["uv", "venv", str(expected_building)]:
            (expected_building / "bin").mkdir(parents=True, exist_ok=True)
            (expected_building / "bin" / "python").write_text("#!/bin/sh\n", encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr("snack.cache._run_uv_command", fake_run)

    result = get_or_create_venv(
        cache_root,
        key,
        runtime_root,
        requirements=tmp_path / "reqs.txt",
        dependencies=("flask",),
    )

    assert result == expected_venv
    assert (result / ".ready").read_text(encoding="utf-8") == "ready"
    assert not expected_building.exists()
    assert (expected_building / "bin").exists() is False
    assert any("uv venv" in " ".join(c) for c in commands)
    assert any("flask" in c for c in commands if c)


def test_stale_building_dir_is_cleaned(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    cache_root = tmp_path / ".snack-cache"
    runtime_root = tmp_path / "runtime"
    runtime_root.mkdir()
    key = "stale"
    building = cache_root / "venvs" / f"{key}.building"
    expected_building = cache_root / "venvs" / f"{key}.building"
    (building / "leftover").mkdir(parents=True, exist_ok=True)
    (building / "leftover" / "a.txt").write_text("leftover", encoding="utf-8")
    expected = cache_root / "venvs" / key

    def fake_run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
        if cmd[:3] == ["uv", "venv", str(expected_building)]:
            (expected_building / "bin").mkdir(parents=True, exist_ok=True)
            (expected_building / "bin" / "python").write_text("#!/bin/sh\n", encoding="utf-8")
            (expected / "bin").mkdir(parents=True, exist_ok=True)
            (expected / "bin" / "python").write_text("#!/bin/sh\n", encoding="utf-8")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr("snack.cache._run_uv_command", fake_run)
    result = get_or_create_venv(cache_root, key, runtime_root)
    assert result == expected
    assert not building.exists()
