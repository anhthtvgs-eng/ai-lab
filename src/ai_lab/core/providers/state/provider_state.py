"""Provider lifecycle states."""

from enum import StrEnum


class ProviderState(StrEnum):
    """Runtime state of provider."""

    CREATED = "CREATED"

    INITIALIZING = "INITIALIZING"

    READY = "READY"

    RUNNING = "RUNNING"

    STOPPING = "STOPPING"

    STOPPED = "STOPPED"

    FAILED = "FAILED"
