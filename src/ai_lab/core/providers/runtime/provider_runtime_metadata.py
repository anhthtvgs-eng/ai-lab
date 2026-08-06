"""Safe provider runtime metadata."""

from dataclasses import dataclass

from ai_lab.core.providers.config.provider_config import ProviderConfig


@dataclass(
    frozen=True,
    slots=True,
)
class ProviderRuntimeMetadata:
    """Non-secret metadata describing a provider runtime."""

    provider_name: str
    provider_type: str
    model: str
    endpoint: str
    timeout: int
    retry_count: int
    temperature: float
    max_tokens: int
    enabled: bool

    @classmethod
    def from_config(
        cls,
        config: ProviderConfig,
    ) -> ProviderRuntimeMetadata:
        """Create safe runtime metadata from provider configuration."""

        return cls(
            provider_name=config.provider_name,
            provider_type=config.provider_type,
            model=config.model,
            endpoint=config.endpoint,
            timeout=config.timeout,
            retry_count=config.retry_count,
            temperature=config.temperature,
            max_tokens=config.max_tokens,
            enabled=config.enabled,
        )
