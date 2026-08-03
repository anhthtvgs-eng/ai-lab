"""Enterprise Provider Factory."""

from ai_lab.core.providers.base_provider import BaseProvider
from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.runtime.provider_runtime_config import (
    ProviderRuntimeConfig,
)


class ProviderFactory:
    """Creates enterprise providers."""

    @staticmethod
    def create(
        runtime: ProviderRuntimeConfig,
    ) -> BaseProvider:
        """
        Create provider from runtime configuration.
        """

        provider = runtime.config.provider_name.lower()

        if provider == "mock":
            return MockProvider()

        raise ValueError(
            f"Unknown provider: {provider}",
        )
