"""Command line interface for the SNACK runtime."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import click

from . import __version__
from .exceptions import SnackDependencyError, SnackError, SnackParseError, SnackSecurityError
from .protocol import EXIT_CODES, capabilities as protocol_capabilities, manifest_schema


def _print_json(payload: Any) -> None:
    click.echo(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True))


def _exit_code_for(exc: Exception) -> int:
    if isinstance(exc, SnackParseError):
        return EXIT_CODES["validation_error"]
    if isinstance(exc, SnackSecurityError):
        return EXIT_CODES["security_error"]
    if isinstance(exc, SnackDependencyError):
        return EXIT_CODES["dependency_error"]
    return EXIT_CODES["runtime_error"]


def _handle_error(exc: Exception, json_output: bool) -> None:
    code = _exit_code_for(exc)
    if json_output:
        _print_json({"success": False, "error": str(exc), "exit_code": code})
    else:
        click.echo(f"error: {exc}", err=True)
    raise click.exceptions.Exit(code)


@click.group()
def main() -> None:
    """SNACK runtime CLI."""


@main.command("version")
@click.option("--json", "json_output", is_flag=True, help="Output machine-readable JSON.")
def version_cmd(json_output: bool) -> None:
    """Show runtime version."""

    payload = {
        "runtime": "snack-runtime",
        "version": __version__,
        "module": str(Path(__file__).resolve().parent),
    }
    if json_output:
        _print_json(payload)
    else:
        click.echo(__version__)


@main.command("capabilities")
@click.option("--json", "json_output", is_flag=True, help="Output machine-readable JSON.")
def capabilities_cmd(json_output: bool) -> None:
    """Show host-CLI discovery metadata."""

    payload = protocol_capabilities()
    if json_output:
        _print_json(payload)
    else:
        for command in payload["commands"]:
            click.echo(command["name"])


@main.group("schema")
def schema_group() -> None:
    """Print machine-readable schemas."""


@schema_group.command("manifest")
@click.option("--json", "json_output", is_flag=True, help="Output machine-readable JSON.")
def schema_manifest_cmd(json_output: bool) -> None:
    """Show SNACK.md frontmatter schema."""

    schema = manifest_schema()
    if json_output:
        _print_json(schema)
    else:
        click.echo("SNACK manifest schema is available with --json.")


@main.command("init")
@click.argument("name")
@click.option("--dir", "target_dir", type=click.Path(path_type=Path), default=None)
def init_cmd(name: str, target_dir: Path | None) -> None:
    """Create a snack scaffold."""

    try:
        from .scaffold import init_snack

        path = init_snack(name, target_dir)
    except Exception as exc:  # pragma: no cover - exercised through integration
        _handle_error(exc, False)
    click.echo(str(path))


@main.command("pack")
@click.argument("folder", type=click.Path(exists=True, file_okay=False, path_type=Path))
@click.option("--output", type=click.Path(file_okay=False, path_type=Path), default=None)
@click.option("--json", "json_output", is_flag=True, help="Output machine-readable JSON.")
def pack_cmd(folder: Path, output: Path | None, json_output: bool) -> None:
    """Package a snack folder."""

    try:
        from .packer import pack

        path = pack(folder, output)
    except click.exceptions.Exit:
        raise
    except Exception as exc:
        _handle_error(exc, json_output)
    payload = {"success": True, "path": str(path)}
    _print_json(payload) if json_output else click.echo(str(path))


@main.command("list")
@click.argument("snacks_dir", type=click.Path(path_type=Path), default=Path("."))
@click.option("--json", "json_output", is_flag=True, help="Output machine-readable JSON.")
def list_cmd(snacks_dir: Path, json_output: bool) -> None:
    """List snack images."""

    images_dir = snacks_dir / "images"
    snacks = []
    if images_dir.exists():
        snacks = [{"name": path.stem, "path": str(path)} for path in sorted(images_dir.glob("*.snack"))]
    payload = {"success": True, "snacks_dir": str(snacks_dir), "snacks": snacks}
    if json_output:
        _print_json(payload)
    else:
        for snack in snacks:
            click.echo(snack["name"])


@main.command("run")
@click.argument("snacks_dir", type=click.Path(path_type=Path), default=Path("."))
@click.option("--once", "once_name", default=None, help="Run one snack by name immediately.")
@click.option("--input", "inputs", multiple=True, help="Input override in key=value form.")
@click.option("--json", "json_output", is_flag=True, help="Output machine-readable JSON.")
def run_cmd(snacks_dir: Path, once_name: str | None, inputs: tuple[str, ...], json_output: bool) -> None:
    """Run due snacks, or one snack with --once."""

    try:
        from .runner import run_cycle, run_snack_by_name

        if once_name:
            result = run_snack_by_name(snacks_dir, once_name, dict(_parse_input(value) for value in inputs))
            payload = result.to_dict()
            if not result.success:
                _print_json(payload) if json_output else click.echo(json.dumps(payload, ensure_ascii=False))
                raise click.exceptions.Exit(result.error_code or EXIT_CODES["runtime_error"])
        else:
            payload = run_cycle(snacks_dir).to_dict()
    except click.exceptions.Exit:
        raise
    except Exception as exc:
        _handle_error(exc, json_output)
    _print_json(payload) if json_output else click.echo(json.dumps(payload, ensure_ascii=False))


@main.group("cache")
def cache_group() -> None:
    """Manage dependency cache."""


@cache_group.command("clear")
@click.argument("snacks_dir", type=click.Path(path_type=Path), default=Path("."))
def cache_clear_cmd(snacks_dir: Path) -> None:
    """Clear cached dependency virtualenvs."""

    try:
        from .cache import clear_cache

        removed = clear_cache(snacks_dir / ".snack-cache")
    except Exception as exc:
        _handle_error(exc, False)
    click.echo(f"removed {removed} cache entries")


def _parse_input(raw: str) -> tuple[str, str]:
    if "=" not in raw:
        raise click.BadParameter("--input must be in key=value form")
    key, value = raw.split("=", 1)
    if not key:
        raise click.BadParameter("--input key cannot be empty")
    return key, value


if __name__ == "__main__":
    sys.exit(main())
