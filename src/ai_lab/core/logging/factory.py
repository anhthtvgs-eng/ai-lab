"""Logging factory."""

import logging

from ai_lab.core.logging.formatter import EnterpriseFormatter


class LoggerFactory:
    """Factory for creating loggers."""

    @staticmethod
    def get_logger(name: str) -> logging.Logger:
        """Return a configured logger."""

        logger = logging.getLogger(name)

        logger.setLevel(logging.INFO)

        if not logger.handlers:
            handler = logging.StreamHandler()

            handler.setFormatter(
                EnterpriseFormatter(),
            )

            logger.addHandler(handler)

        return logger
