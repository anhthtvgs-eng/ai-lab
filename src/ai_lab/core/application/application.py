"""Enterprise application."""

from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.bootstrap.bootstrap import create_container


class Application:
    """Main application object."""

    def __init__(self) -> None:
        self.container = create_container()
        self.state = ApplicationState.CREATED

    def start(self) -> None:
        """Start the application."""

        self.state = ApplicationState.RUNNING

    def stop(self) -> None:
        """Stop the application."""

        self.state = ApplicationState.STOPPED
