from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from snack.exceptions import (
    SnackLLMConfigError,
    SnackLLMDisabledError,
    SnackLLMError,
)
from snack.sdk import emit, get_context_path, get_input, llm


def test_llm_refuses_when_tier_is_none(monkeypatch):
    monkeypatch.setenv("SNACK_LLM_TIER", "none")
    with pytest.raises(SnackLLMDisabledError):
        llm("hello")


def test_llm_substitutes_json_argv_template(monkeypatch):
    monkeypatch.setenv(
        "SNACK_LLM_COMMAND_JSON",
        '["fake-llm", "--prompt", "{prompt}", "--system", "{system}", "--model", "{model}"]',
    )

    called = {}

    def fake_run(cmd, capture_output, text, timeout):
        called["cmd"] = cmd
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=0,
            stdout="ok answer\n",
            stderr="",
        )

    monkeypatch.setattr("snack.sdk.subprocess.run", fake_run)
    got = llm("hello", system="system msg")

    assert called["cmd"] == [
        "fake-llm",
        "--prompt",
        "hello",
        "--system",
        "system msg",
        "--model",
        "",
    ]
    assert got == "ok answer"


def test_llm_built_in_adapter_claude(monkeypatch):
    monkeypatch.delenv("SNACK_LLM_COMMAND_JSON", raising=False)
    monkeypatch.setenv("SNACK_LLM_ADAPTER", "claude")
    monkeypatch.setenv("SNACK_LLM_CLI", "/usr/local/bin/claude")
    monkeypatch.setenv("SNACK_LLM_MODEL", "opus-4")

    commands = {}

    def fake_run(cmd, capture_output, text, timeout):
        commands["cmd"] = cmd
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=0,
            stdout="done\n",
            stderr="",
        )

    monkeypatch.setattr("snack.sdk.subprocess.run", fake_run)
    got = llm("prompt")

    assert commands["cmd"] == [
        "/usr/local/bin/claude",
        "chat",
        "-p",
        "prompt",
        "--system",
        "",
        "--model",
        "opus-4",
    ]
    assert got == "done"


def test_llm_unknown_adapter_raises_config_error(monkeypatch):
    monkeypatch.delenv("SNACK_LLM_COMMAND_JSON", raising=False)
    monkeypatch.delenv("SNACK_LLM_CLI", raising=False)
    monkeypatch.setenv("SNACK_LLM_ADAPTER", "not-a-real-adapter")

    with pytest.raises(SnackLLMConfigError):
        llm("prompt")


def test_llm_infers_adapter_from_cli_name(monkeypatch):
    monkeypatch.delenv("SNACK_LLM_COMMAND_JSON", raising=False)
    monkeypatch.delenv("SNACK_LLM_ADAPTER", raising=False)
    monkeypatch.setenv("SNACK_LLM_CLI", "codex")
    monkeypatch.setenv("SNACK_LLM_MODEL", "gpt-5")

    observed = {}

    def fake_run(cmd, capture_output, text, timeout):
        observed["cmd"] = cmd
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=0,
            stdout="ok",
            stderr="",
        )

    monkeypatch.setattr("snack.sdk.subprocess.run", fake_run)
    llm("prompt", system="system")

    assert observed["cmd"] == ["codex", "--prompt", "prompt", "--model", "gpt-5"]


def test_llm_non_zero_exit_raises_llm_error(monkeypatch):
    monkeypatch.setenv(
        "SNACK_LLM_COMMAND_JSON",
        '["fake-llm", "--prompt", "{prompt}"]',
    )
    monkeypatch.setenv("SNACK_LLM_TIER", "medium")

    def fake_run(cmd, capture_output, text, timeout):
        return subprocess.CompletedProcess(
            args=cmd,
            returncode=5,
            stdout="",
            stderr="boom",
        )

    monkeypatch.setattr("snack.sdk.subprocess.run", fake_run)
    with pytest.raises(SnackLLMError, match="boom"):
        llm("ignored")


def test_emit_writes_to_path(tmp_path, monkeypatch):
    out = tmp_path / "result.json"
    monkeypatch.setenv("SNACK_OUTPUT_PATH", str(out))
    emit({"x": 1})
    assert out.read_text(encoding="utf-8") == '{"x": 1}'


def test_emit_prints_to_stdout_if_no_path(capsys, monkeypatch):
    monkeypatch.delenv("SNACK_OUTPUT_PATH", raising=False)
    emit({"hello": "world"})
    captured = capsys.readouterr().out.strip()
    assert captured == '__SNACK_EMIT__:{"hello": "world"}'


def test_get_input_normalization(monkeypatch):
    monkeypatch.setenv("SNACK_INPUT_USER_NAME", "alice")
    monkeypatch.setenv("SNACK_INPUT_API_KEY", "abc")
    assert get_input("user-name") == "alice"
    assert get_input("api.key") == "abc"
    assert get_input("missing", default="d") == "d"


def test_get_context_path_env_or_default(monkeypatch, tmp_path):
    monkeypatch.setenv("SNACK_CONTEXT_PATH", str(tmp_path / "ctx"))
    assert get_context_path() == Path(str(tmp_path / "ctx"))
    monkeypatch.delenv("SNACK_CONTEXT_PATH", raising=False)
    assert get_context_path() == Path("./context")
