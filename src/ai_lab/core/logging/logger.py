"""Enterprise logger wrapper."""

import logging

from ai_lab.core.logging.manager import LoggingManager


class EnterpriseLogger:
    """High-level logger wrapper."""

    def __init__(self, name: str) -> None:
        self._logger: logging.Logger = LoggingManager().get_logger(name)

    def debug(self, message: str) -> None:
        """Log debug message."""

        self._logger.debug(message)

    def info(self, message: str) -> None:
        """Log info message."""

        self._logger.info(message)

    def warning(self, message: str) -> None:
        """Log warning message."""

        self._logger.warning(message)

    def error(self, message: str) -> None:
        """Log error message."""

        self._logger.error(message)

    def critical(self, message: str) -> None:
        """Log critical message."""

        self._logger.critical(message)
