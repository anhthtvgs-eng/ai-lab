"""Base exception classes for AI-Lab."""

from typing import Any


class AILabError(Exception):
    """Base exception for all AI-Lab errors."""

    def __init__(
        self,
        message: str,
        *,
        error_code: str = "AI_LAB_ERROR",
        details: dict[str, Any] | None = None,
        cause: Exception | None = None,
    ) -> None:
        super().__init__(message)

        self.message = message
        self.error_code = error_code
        self.details = details or {}
        self.cause = cause

    def __str__(self) -> str:
        """Return readable error string."""

        return f"[{self.error_code}] {self.message}"
