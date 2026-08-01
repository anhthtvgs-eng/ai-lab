"""Configuration exceptions."""

from typing import Any

from ai_lab.core.exceptions.base import AILabError


class ConfigurationError(AILabError):
    """Raised when configuration loading fails."""

    def __init__(
        self,
        message: str,
        *,
        details: dict[str, Any] | None = None,
        cause: Exception | None = None,
    ) -> None:
        super().__init__(
            message,
            error_code="CONFIGURATION_ERROR",
            details=details,
            cause=cause,
        )
