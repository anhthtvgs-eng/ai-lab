"""Enterprise provider runtime configuration."""

from dataclasses import dataclass

from ai_lab.core.providers.config.provider_config import (
    ProviderConfig,
)
from ai_lab.core.providers.secrets.provider_secret import (
    ProviderSecret,
)


@dataclass(slots=True)
class ProviderRuntimeConfig:
    """Runtime configuration used by providers."""

    config: ProviderConfig

    secret: ProviderSecret
