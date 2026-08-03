"""Enterprise provider registry."""

from ai_lab.core.providers.base_provider import BaseProvider


class ProviderRegistry:
    """Registry for provider implementations."""

    def __init__(self) -> None:
        """Initialize registry."""

        self._providers: dict[
            str,
            type[BaseProvider],
        ] = {}

    def register(
        self,
        name: str,
        provider: type[BaseProvider],
    ) -> None:
        """Register provider."""

        self._providers[name.lower()] = provider

    def get(
        self,
        name: str,
    ) -> type[BaseProvider]:
        """Get provider class."""

        key = name.lower()

        if key not in self._providers:
            raise ValueError(
                f"Provider '{name}' is not registered.",
            )

        return self._providers[key]

    def exists(
        self,
        name: str,
    ) -> bool:
        """Check provider existence."""

        return name.lower() in self._providers

    def providers(self) -> list[str]:
        """Return registered providers."""

        return list(
            self._providers.keys(),
        )
