import json

from click.testing import CliRunner

from snack.cli import main


def test_capabilities_json_is_machine_readable():
    result = CliRunner().invoke(main, ["capabilities", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.output)
    command_names = {command["name"] for command in payload["commands"]}
    assert payload["runtime"] == "snack-runtime"
    assert "snack capabilities --json" in command_names
    assert "SNACK_LLM_COMMAND_JSON" in payload["environment"]
    assert payload["exit_codes"]["security_error"] == 3


def test_manifest_schema_json_exposes_required_fields():
    result = CliRunner().invoke(main, ["schema", "manifest", "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload["required"] == ["name", "version", "entry"]
    assert "requires" in payload["properties"]


def test_list_json_works_without_host_specific_cli(tmp_path):
    (tmp_path / "images").mkdir()
    (tmp_path / "images" / "demo.snack").write_bytes(b"placeholder")

    result = CliRunner().invoke(main, ["list", str(tmp_path), "--json"])

    assert result.exit_code == 0
    payload = json.loads(result.output)
    assert payload["success"] is True
    assert payload["snacks"][0]["name"] == "demo"

