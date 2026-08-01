"""Logging formatter."""

import logging


class EnterpriseFormatter(logging.Formatter):
    """Enterprise log formatter."""

    DEFAULT_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"

    DEFAULT_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

    def __init__(self) -> None:
        super().__init__(
            fmt=self.DEFAULT_FORMAT,
            datefmt=self.DEFAULT_DATE_FORMAT,
        )
