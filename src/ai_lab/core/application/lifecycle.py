"""Application lifecycle definitions."""

from enum import Enum, auto


class ApplicationState(Enum):
    """Represents the lifecycle state of the application."""

    CREATED = auto()
    INITIALIZED = auto()
    STARTING = auto()
    RUNNING = auto()
    STOPPING = auto()
    STOPPED = auto()
