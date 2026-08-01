"""Container exceptions."""

from typing import Any

from ai_lab.core.exceptions.base import AILabError


class ContainerError(AILabError):
    """Raised when dependency container operations fail."""

    def __init__(
        self,
        message: str,
        *,
        details: dict[str, Any] | None = None,
        cause: Exception | None = None,
    ) -> None:
        super().__init__(
            message,
            error_code="CONTAINER_ERROR",
            details=details,
            cause=cause,
        )
