"""Provider exceptions."""

from typing import Any

from ai_lab.core.exceptions.base import AILabError


class ProviderError(AILabError):
    """Raised when an AI provider operation fails."""

    def __init__(
        self,
        message: str,
        *,
        details: dict[str, Any] | None = None,
        cause: Exception | None = None,
    ) -> None:
        super().__init__(
            message,
            error_code="PROVIDER_ERROR",
            details=details,
            cause=cause,
        )
