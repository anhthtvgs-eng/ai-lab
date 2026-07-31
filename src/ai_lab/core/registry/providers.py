"""Application service providers."""

from ai_lab.core.container.container import Container


class Providers:
    """Registers default application services."""

    def __init__(self, container: Container) -> None:
        self._container = container

    def register_defaults(self) -> None:
        """Register built-in services."""

        self._container.register(
            "application_name",
            "AI-Lab Enterprise Assistant",
        )

        self._container.register(
            "application_version",
            "0.1.0",
        )
