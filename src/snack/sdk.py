"""Small SDK helpers exposed to snack runtime scripts."""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any, Dict, List

from .exceptions import SnackLLMConfigError, SnackLLMDisabledError, SnackLLMError


def _normalize_input_key(key: str) -> str:
    return key.upper().replace("-", "_").replace(".", "_")


def get_input(key: str, default: Any = None) -> Any:
    """Read normalized ``SNACK_INPUT_*`` variable."""

    env_key = f"SNACK_INPUT_{_normalize_input_key(key)}"
    return os.getenv(env_key, default)


def get_context_path() -> Path:
    """Return context directory path from environment or default ``./context``."""

    return Path(os.getenv("SNACK_CONTEXT_PATH", "./context"))


def _render_template_argument(
    argument: str, *, prompt: str, system: str | None, model: str | None
) -> str:
    return (
        argument.replace("{prompt}", prompt)
        .replace("{system}", system or "")
        .replace("{model}", model or "")
    )


def _build_from_json_template(
    template: object, *, prompt: str, system: str | None, model: str | None
) -> List[str]:
    if not isinstance(template, list) or not all(isinstance(i, str) for i in template):
        raise SnackLLMConfigError(
            "SNACK_LLM_COMMAND_JSON must be a JSON list of strings."
        )
    rendered = [
        _render_template_argument(item, prompt=prompt, system=system, model=model).strip()
        for item in template
    ]
    return [item for item in rendered if item != ""]


_BUILTIN_ADAPTERS: Dict[str, List[str]] = {
    "claude": [
        "{cli}",
        "chat",
        "-p",
        "{prompt}",
        "--system",
        "{system}",
        "--model",
        "{model}",
    ],
    "codex": [
        "{cli}",
        "--prompt",
        "{prompt}",
        "--model",
        "{model}",
    ],
    "generic-prompt-flag": [
        "{cli}",
        "--prompt",
        "{prompt}",
        "--model",
        "{model}",
        "--system",
        "{system}",
    ],
}


def _build_adapter_command(
    *, adapter: str | None, cli: str | None, prompt: str, system: str | None, model: str | None
) -> List[str]:
    if adapter:
        if adapter not in _BUILTIN_ADAPTERS:
            raise SnackLLMConfigError(
                "Unknown SNACK_LLM_ADAPTER. Set SNACK_LLM_COMMAND_JSON with a valid template."
            )
        template = _BUILTIN_ADAPTERS[adapter].copy()
    elif cli:
        cli_name = os.path.basename(cli).lower()
        template = _BUILTIN_ADAPTERS.get(cli_name, _BUILTIN_ADAPTERS["generic-prompt-flag"]).copy()
    else:
    # Unknown config without command template: caller did not provide a usable adapter.
        raise SnackLLMConfigError(
            "No SNACK_LLM_COMMAND_JSON, SNACK_LLM_ADAPTER, or SNACK_LLM_CLI configured."
        )

    if "{cli}" in template:
        template = [item.replace("{cli}", cli or "snack-llm") for item in template]

    return _build_from_json_template(template, prompt=prompt, system=system, model=model)


def _build_command(prompt: str, system: str | None) -> List[str]:
    model = os.getenv("SNACK_LLM_MODEL")
    cli_command_json = os.getenv("SNACK_LLM_COMMAND_JSON")
    if cli_command_json:
        try:
            raw_template = json.loads(cli_command_json)
        except json.JSONDecodeError as exc:
            raise SnackLLMConfigError("Invalid SNACK_LLM_COMMAND_JSON payload.") from exc
        return _build_from_json_template(
            raw_template, prompt=prompt, system=system, model=model
        )

    adapter = os.getenv("SNACK_LLM_ADAPTER", "").strip().lower()
    cli = os.getenv("SNACK_LLM_CLI")
    return _build_adapter_command(
        adapter=adapter or None,
        cli=cli,
        prompt=prompt,
        system=system,
        model=model,
    )


def llm(prompt: str, system: str | None = None) -> str:
    """Invoke configured LLM CLI and return stdout."""

    tier = os.getenv("SNACK_LLM_TIER", "medium").lower()
    if tier == "none":
        raise SnackLLMDisabledError("LLM access disabled via SNACK_LLM_TIER=none.")

    command = _build_command(prompt=prompt, system=system)
    result = subprocess.run(
        command, capture_output=True, text=True, timeout=120
    )
    if result.returncode != 0:
        raise SnackLLMError(result.stderr or "LLM command failed.")
    return result.stdout.strip()


def emit(result: Any) -> None:
    """Emit snack result either to file (if configured) or stdout."""

    payload = json.dumps(result)
    output_path = os.getenv("SNACK_OUTPUT_PATH")
    if output_path:
        Path(output_path).write_text(payload, encoding="utf-8")
    else:
        print(f"__SNACK_EMIT__:{payload}")
