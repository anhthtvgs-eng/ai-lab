"""Enterprise provider configuration."""

from dataclasses import dataclass


@dataclass(slots=True)
class ProviderConfig:
    """Provider runtime configuration."""

    provider_name: str

    provider_type: str

    model: str

    endpoint: str

    timeout: int = 60

    retry_count: int = 3

    temperature: float = 0.0

    max_tokens: int = 4096

    enabled: bool = True
