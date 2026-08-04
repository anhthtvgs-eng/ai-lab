"""Enterprise provider lifecycle manager."""

from ai_lab.core.providers.lifecycle.provider_lifecycle import (
    ProviderLifecycleProvider,
)


class ProviderLifecycleManager:
    """Manage provider lifecycle."""

    def __init__(self) -> None:
        """Initialize lifecycle manager."""

        self._providers: list[ProviderLifecycleProvider] = []

    def register(
        self,
        provider: ProviderLifecycleProvider,
    ) -> None:
        """Register provider."""

        self._providers.append(provider)

    def providers(
        self,
    ) -> list[ProviderLifecycleProvider]:
        """Return registered providers."""

        return self._providers

    def initialize(
        self,
        provider: ProviderLifecycleProvider,
    ) -> None:
        """Initialize provider."""

        provider.initialize()

    def start(
        self,
        provider: ProviderLifecycleProvider,
    ) -> None:
        """Start provider."""

        provider.start()

    def stop(
        self,
        provider: ProviderLifecycleProvider,
    ) -> None:
        """Stop provider."""

        provider.stop()

    def shutdown(
        self,
        provider: ProviderLifecycleProvider,
    ) -> None:
        """Shutdown provider."""

        provider.shutdown()

    def health(
        self,
        provider: ProviderLifecycleProvider,
    ) -> bool:
        """Check provider health."""

        return provider.health_check()

    def initialize_all(self) -> None:
        """Initialize all providers."""

        for provider in self._providers:
            provider.initialize()

    def start_all(self) -> None:
        """Start all providers."""

        for provider in self._providers:
            provider.start()

    def stop_all(self) -> None:
        """Stop all providers."""

        for provider in self._providers:
            provider.stop()

    def shutdown_all(self) -> None:
        """Shutdown all providers."""

        for provider in self._providers:
            provider.shutdown()

    def health_all(self) -> dict[str, bool]:
        """Return health of all providers."""

        return {
            provider.provider_name: provider.health_check()
            for provider in self._providers
        }
