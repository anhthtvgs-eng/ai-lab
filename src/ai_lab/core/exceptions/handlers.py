"""Enterprise exception handlers."""

import traceback

from ai_lab.core.exceptions.base import AILabError
from ai_lab.core.exceptions.error_result import ErrorResult
from ai_lab.core.logging.logger import EnterpriseLogger

logger = EnterpriseLogger(__name__)


class ExceptionHandler:
    """Centralized exception handler."""

    @staticmethod
    def handle(error: Exception) -> ErrorResult:
        """Handle application exceptions."""

        logger.error(
            f"Exception Type : {type(error).__name__}",
        )

        logger.error(
            f"Message        : {error}",
        )

        if isinstance(error, AILabError):
            logger.error(
                f"Error Code     : {error.error_code}",
            )
            return ErrorResult(
                error_type=type(error).__name__,
                error_code=error.error_code,
                message=error.message,
                details=error.details,
            )

        logger.error(
            traceback.format_exc(),
        )
        return ErrorResult(
            error_type=type(error).__name__,
            error_code="UNEXPECTED_ERROR",
            message=str(error),
            details={},
        )
