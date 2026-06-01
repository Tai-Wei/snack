"""Runtime exceptions used across SNACK modules."""


class SnackError(Exception):
    """Base class for SNACK runtime errors."""


class SnackParseError(SnackError):
    """Raised when SNACK.md is invalid."""


class SnackSecurityError(SnackError):
    """Raised when an unsafe snack archive or entry path is detected."""


class SnackLLMDisabledError(SnackError):
    """Raised when a snack calls llm() without LLM permission."""


class SnackLLMConfigError(SnackError):
    """Raised when no usable LLM CLI adapter is configured."""


class SnackLLMError(SnackError):
    """Raised when a configured LLM CLI call fails."""


class SnackDependencyError(SnackError):
    """Raised when dependency environment creation fails."""

