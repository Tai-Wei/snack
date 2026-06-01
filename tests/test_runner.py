from __future__ import annotations

import json
import zipfile
from pathlib import Path

from snack.runner import run_cycle, run_snack, run_snack_by_name


def _write_snack_archive(
    path: Path,
    *,
    name: str = "demo",
    schedule: str | None = None,
    script: str | None = None,
) -> Path:
    schedule_line = f"schedule: {json.dumps(schedule)}\n" if schedule is not None else ""
    script_body = script or (
        "import json, os\n"
        "with open(os.environ['SNACK_OUTPUT_PATH'], 'w', encoding='utf-8') as f:\n"
        "    json.dump({'ok': True}, f)\n"
    )
    snack_md = (
        "---\n"
        f"name: {name}\n"
        "version: 0.1.0\n"
        f"{schedule_line}"
        "entry: scripts/run.py\n"
        "---\n"
    )
    with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("SNACK.md", snack_md)
        zf.writestr("scripts/run.py", script_body)
    return path


def test_run_snack_success_writes_result_and_cleans_tmp(tmp_path: Path) -> None:
    snack_path = _write_snack_archive(tmp_path / "demo.snack", name="demo")
    tmp_dir = tmp_path / ".snack-tmp"

    result = run_snack(snack_path, tmp_path / "results", tmp_dir, snacks_dir=tmp_path)

    assert result.success is True
    assert result.output == {"ok": True}
    result_files = list((tmp_path / "results" / "demo").glob("*.json"))
    assert len(result_files) == 1
    payload = json.loads(result_files[0].read_text(encoding="utf-8"))
    assert payload["success"] is True
    assert list(tmp_dir.iterdir()) == []


def test_run_snack_by_name_uses_images_directory_and_stdout_emit(tmp_path: Path) -> None:
    images = tmp_path / "images"
    images.mkdir()
    script = "print('__SNACK_EMIT__:' + '{\"from_stdout\": true}')\n"
    _write_snack_archive(images / "hello.snack", name="hello", script=script)

    result = run_snack_by_name(tmp_path, "hello")

    assert result.success is True
    assert result.output == {"from_stdout": True}


def test_run_snack_rejects_zip_path_traversal(tmp_path: Path) -> None:
    archive = tmp_path / "bad.snack"
    with zipfile.ZipFile(archive, "w") as zf:
        zf.writestr("../evil.py", "print('bad')\n")

    result = run_snack(archive, tmp_path / "results", tmp_path / ".snack-tmp", snacks_dir=tmp_path)

    assert result.success is False
    assert "Unsafe archive path" in (result.error or "")
    assert list((tmp_path / "results" / "bad").glob("*.json"))


def test_run_cycle_runs_first_due_snack_and_writes_report(tmp_path: Path) -> None:
    images = tmp_path / "images"
    images.mkdir()
    _write_snack_archive(images / "due.snack", name="due", schedule="* * * * *")

    report = run_cycle(tmp_path)

    assert report.stats == {"total": 1, "succeeded": 1, "failed": 0}
    assert list((tmp_path / "reports").glob("*.json"))
