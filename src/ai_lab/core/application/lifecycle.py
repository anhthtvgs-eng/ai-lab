"""Application lifecycle states."""

from enum import StrEnum


class ApplicationState(StrEnum):
    """Application lifecycle."""

    CREATED = "CREATED"

    STARTING = "STARTING"

    RUNNING = "RUNNING"

    STOPPING = "STOPPING"

    STOPPED = "STOPPED"
