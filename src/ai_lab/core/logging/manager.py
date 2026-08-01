"""Enterprise logging manager."""

import logging

from ai_lab.core.logging.factory import LoggerFactory


class LoggingManager:
    """Central logging manager."""

    def __init__(self) -> None:
        self._cache: dict[str, logging.Logger] = {}

    def get_logger(self, name: str) -> logging.Logger:
        """Return a cached logger."""

        if name not in self._cache:
            self._cache[name] = LoggerFactory.get_logger(name)

        return self._cache[name]
