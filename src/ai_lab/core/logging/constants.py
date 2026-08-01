"""Logging constants."""

from enum import StrEnum


class LogLevel(StrEnum):
    """Supported log levels."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class LogHandler(StrEnum):
    """Supported logging handlers."""

    CONSOLE = "console"
    FILE = "file"
    JSON = "json"
