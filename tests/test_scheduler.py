from datetime import datetime, timezone
from pathlib import Path

from snack.scheduler import get_last_run_time, is_due


def create_result_file(results_dir: Path, name: str, filename: str) -> None:
    (results_dir / name).mkdir(parents=True, exist_ok=True)
    (results_dir / name / f"{filename}.json").write_text("{}", encoding="utf-8")


def test_get_last_run_time_reads_latest_iso_filename(tmp_path: Path) -> None:
    results = tmp_path / "results"
    create_result_file(results, "demo", "2026-06-01T09-00-00Z")
    create_result_file(results, "demo", "2026-06-02T08-00-00Z")
    create_result_file(results, "demo", "bad-filename")

    value = get_last_run_time("demo", results)
    assert value is not None
    assert value.isoformat() == "2026-06-02T08:00:00+00:00"


def test_is_due_is_false_when_no_schedule() -> None:
    manifest = type("M", (), {"schedule": None, "name": "demo"})()
    assert is_due(manifest, Path("/tmp")) is False


def test_is_due_first_run_true(tmp_path: Path) -> None:
    manifest = type("M", (), {"schedule": "*/5 * * * *", "name": "demo"})()
    assert is_due(manifest, tmp_path / "results") is True


def test_is_due_uses_latest_failed_result_as_last_run(tmp_path: Path) -> None:
    results = tmp_path / "results"
    create_result_file(results, "demo", "2026-06-02T10-00-00Z")
    create_result_file(results, "demo", "2026-06-02T10-10-00Z")

    fixed_now = datetime(2026, 6, 2, 10, 12, 0, tzinfo=timezone.utc)
    manifest = {"name": "demo", "schedule": "*/5 * * * *"}
    assert is_due(manifest, results, now=fixed_now) is False

    too_late = datetime(2026, 6, 2, 10, 15, 0, tzinfo=timezone.utc)
    assert is_due(manifest, results, now=too_late) is True
