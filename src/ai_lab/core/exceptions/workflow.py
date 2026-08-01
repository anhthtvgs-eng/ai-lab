"""Workflow exceptions."""

from typing import Any

from ai_lab.core.exceptions.base import AILabError


class WorkflowError(AILabError):
    """Raised when workflow execution fails."""

    def __init__(
        self,
        message: str,
        *,
        details: dict[str, Any] | None = None,
        cause: Exception | None = None,
    ) -> None:
        super().__init__(
            message,
            error_code="WORKFLOW_ERROR",
            details=details,
            cause=cause,
        )
