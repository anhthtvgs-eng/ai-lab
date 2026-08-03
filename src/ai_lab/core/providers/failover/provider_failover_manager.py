"""Enterprise provider failover manager."""

from ai_lab.core.providers.failover.provider_failover import (
    ProviderFailover,
)


class ProviderFailoverManager:
    """Manage provider failover."""

    def __init__(self) -> None:
        self._providers: dict[str, ProviderFailover] = {}

    def register(
        self,
        provider_name: str,
    ) -> None:
        """Register provider."""

        self._providers.setdefault(
            provider_name,
            ProviderFailover(provider_name),
        )

    def mark_failed(
        self,
        provider_name: str,
        message: str,
    ) -> None:
        """Mark provider failed."""

        self._providers[provider_name].mark_failed(message)

    def recover(
        self,
        provider_name: str,
    ) -> None:
        """Recover provider."""

        self._providers[provider_name].recover()

    def available(self) -> list[str]:
        """Return healthy providers."""

        return [
            provider.provider_name
            for provider in self._providers.values()
            if not provider.failed
        ]

    def failed(self) -> list[str]:
        """Return failed providers."""

        return [
            provider.provider_name
            for provider in self._providers.values()
            if provider.failed
        ]
