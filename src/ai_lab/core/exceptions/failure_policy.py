"""Enterprise failure policy."""

from enum import Enum


class FailurePolicy(Enum):
    """Application failure handling policy."""

    CONTINUE = "continue"

    RETRY = "retry"

    SHUTDOWN = "shutdown"

    PANIC = "panic"
