"""Enterprise provider lifecycle contract."""

from abc import ABC, abstractmethod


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
