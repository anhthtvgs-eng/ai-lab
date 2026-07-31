"""Application core."""

from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.container.container import Container


class Application:
    """Application root object."""

    def __init__(self) -> None:
        self.state = ApplicationState.CREATED
        self.container = Container()

    def initialize(self) -> None:
        """Initialize the application."""
        self.state = ApplicationState.INITIALIZED

    def start(self) -> None:
        """Start the application."""
        self.state = ApplicationState.RUNNING

    def stop(self) -> None:
        """Stop the application."""
        self.state = ApplicationState.STOPPED
