"""Service registrar."""

from typing import Any

from ai_lab.core.container.container import Container


class Registrar:
    """Registers services into the container."""

    def __init__(self, container: Container) -> None:
        self._container = container

    def register(self, name: str, service: Any) -> None:
        """Register a service."""

        self._container.register(name, service)
