"""Machine-readable CLI protocol metadata."""

from __future__ import annotations

from . import __version__

MANIFEST_SCHEMA_VERSION = "0.1"

EXIT_CODES = {
    "success": 0,
    "runtime_error": 1,
    "validation_error": 2,
    "security_error": 3,
    "dependency_error": 4,
    "timeout": 124,
}


def manifest_schema() -> dict:
    """Return the SNACK.md frontmatter JSON Schema."""

    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "https://snack-runtime.local/schema/manifest.json",
        "title": "SNACK Manifest",
        "type": "object",
        "additionalProperties": True,
        "required": ["name", "version", "entry"],
        "properties": {
            "name": {"type": "string", "minLength": 1},
            "version": {"type": "string", "minLength": 1},
            "description": {"type": "string"},
            "schedule": {"type": ["string", "null"]},
            "entry": {"type": "string", "minLength": 1},
            "requires": {
                "type": "object",
                "additionalProperties": True,
                "properties": {
                    "llm": {
                        "type": "string",
                        "enum": ["none", "small", "medium", "large"],
                        "default": "none",
                    },
                    "tools": {
                        "type": "array",
                        "items": {"type": "string"},
                        "default": [],
                    },
                    "dependencies": {
                        "type": "array",
                        "items": {"type": "string"},
                        "default": [],
                    },
                },
            },
            "inputs": {
                "type": "object",
                "additionalProperties": True,
                "default": {},
            },
            "provenance": {
                "type": "object",
                "additionalProperties": True,
            },
        },
    }


def capabilities() -> dict:
    """Return the stable protocol surface for host CLI discovery."""

    commands = [
        {
            "name": "snack capabilities --json",
            "description": "Return machine-readable runtime capabilities.",
            "json": True,
        },
        {
            "name": "snack schema manifest --json",
            "description": "Return SNACK.md frontmatter JSON Schema.",
            "json": True,
        },
        {
            "name": "snack version --json",
            "description": "Return runtime version and module path.",
            "json": True,
        },
        {
            "name": "snack init NAME [--dir DIR]",
            "description": "Create a snack scaffold.",
            "json": False,
        },
        {
            "name": "snack pack FOLDER [--output DIR] [--json]",
            "description": "Package a snack directory into images/<name>.snack.",
            "json": True,
        },
        {
            "name": "snack list [SNACKS_DIR] [--json]",
            "description": "List snack images and scheduling status.",
            "json": True,
        },
        {
            "name": "snack run [SNACKS_DIR] [--json]",
            "description": "Run all due snacks.",
            "json": True,
        },
        {
            "name": "snack run --once NAME [SNACKS_DIR] [--input k=v] [--json]",
            "description": "Run one snack immediately, bypassing scheduling.",
            "json": True,
        },
        {
            "name": "snack cache clear [SNACKS_DIR]",
            "description": "Clear cached dependency virtualenvs.",
            "json": False,
        },
    ]
    return {
        "runtime": "snack-runtime",
        "version": __version__,
        "manifest_schema_version": MANIFEST_SCHEMA_VERSION,
        "commands": commands,
        "directories": {
            "images": "images",
            "results": "results",
            "reports": "reports",
            "cache": ".snack-cache",
            "tmp": ".snack-tmp",
        },
        "environment": [
            "SNACK_OUTPUT_PATH",
            "SNACK_CONTEXT_PATH",
            "SNACK_LLM_TIER",
            "SNACK_LLM_COMMAND_JSON",
            "SNACK_LLM_ADAPTER",
            "SNACK_LLM_CLI",
            "SNACK_LLM_MODEL",
            "SNACK_INPUT_*",
        ],
        "exit_codes": EXIT_CODES,
    }

