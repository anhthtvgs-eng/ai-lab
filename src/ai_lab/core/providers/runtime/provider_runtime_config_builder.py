"""Enterprise provider runtime configuration builder."""

from ai_lab.core.providers.config.provider_config_loader import (
    ProviderConfigLoader,
)
from ai_lab.core.providers.runtime.provider_runtime_config import (
    ProviderRuntimeConfig,
)
from ai_lab.core.providers.secrets.provider_secret_manager import (
    ProviderSecretManager,
)
from ai_lab.core.providers.validation.provider_config_validator import (
    ProviderConfigValidator,
)


class ProviderRuntimeConfigBuilder:
    """Build runtime configuration for providers."""

    @staticmethod
    def build(
        provider_name: str,
    ) -> ProviderRuntimeConfig:
        """Build runtime configuration."""

        provider = provider_name.lower()

        if provider == "mock":
            return ProviderRuntimeConfigBuilder._build_mock()

        raise ValueError(
            f"Unknown provider: {provider_name}",
        )

    @staticmethod
    def _build_mock() -> ProviderRuntimeConfig:
        """Build Mock Provider runtime."""

        config = ProviderConfigLoader.load_mock()

        ProviderConfigValidator.validate(
            config,
        )

        secret = ProviderSecretManager.load_mock()

        return ProviderRuntimeConfig(
            config=config,
            secret=secret,
        )
