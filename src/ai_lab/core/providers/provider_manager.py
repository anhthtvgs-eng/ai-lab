"""Enterprise provider manager."""

from ai_lab.core.providers.base_provider import BaseProvider


class ProviderManager:
    """Manage all registered providers."""

    def __init__(self) -> None:
        self._providers: dict[
            str,
            BaseProvider,
        ] = {}

    def register(
        self,
        provider: BaseProvider,
    ) -> None:
        """Register a provider."""

        self._providers[provider.provider_name.lower()] = provider

    def get_provider(
        self,
        provider_name: str,
    ) -> BaseProvider:
        """Return a provider."""

        return self._providers[provider_name.lower()]

    def has_provider(
        self,
        provider_name: str,
    ) -> bool:
        """Check provider existence."""

        return provider_name.lower() in self._providers

    def providers(
        self,
    ) -> list[str]:
        """Return provider names."""

        return sorted(
            self._providers.keys(),
        )
