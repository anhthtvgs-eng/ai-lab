"""Enterprise provider contract."""

from abc import ABC, abstractmethod
from typing import Any


class BaseProvider(ABC):
    """Base contract for every provider."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return provider name."""

    @property
    @abstractmethod
    def provider_type(self) -> str:
        """Return provider type."""

    @abstractmethod
    def initialize(self) -> None:
        """Initialize provider."""

    @abstractmethod
    def shutdown(self) -> None:
        """Shutdown provider."""

    @abstractmethod
    def health_check(self) -> bool:
        """Return provider health."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> str:
        """Generate response."""
