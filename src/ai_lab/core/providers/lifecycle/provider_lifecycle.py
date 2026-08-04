"""Enterprise provider lifecycle contracts."""

from abc import ABC, abstractmethod
from typing import Protocol


class ProviderLifecycle(ABC):
    """Lifecycle contract for providers."""

    @abstractmethod
    def initialize(self) -> None:
        """Initialize provider."""
        raise NotImplementedError

    @abstractmethod
    def start(self) -> None:
        """Start provider."""
        raise NotImplementedError

    @abstractmethod
    def stop(self) -> None:
        """Stop provider."""
        raise NotImplementedError

    @abstractmethod
    def shutdown(self) -> None:
        """Shutdown provider."""
        raise NotImplementedError

    @abstractmethod
    def health_check(self) -> bool:
        """Check provider health."""
        raise NotImplementedError


class ProviderLifecycleProvider(Protocol):
    """Protocol for providers managed by the lifecycle manager."""

    @property
    def provider_name(self) -> str:
        """Return provider name."""
        ...

    def initialize(self) -> None:
        """Initialize provider."""
        ...

    def start(self) -> None:
        """Start provider."""
        ...

    def stop(self) -> None:
        """Stop provider."""
        ...

    def shutdown(self) -> None:
        """Shutdown provider."""
        ...

    def health_check(self) -> bool:
        """Check provider health."""
        ...
