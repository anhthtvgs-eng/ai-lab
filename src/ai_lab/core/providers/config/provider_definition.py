"""Provider definition contract."""

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ProviderDefinition:
    """Immutable definition of a provider."""

    name: str
    provider_type: str
    implementation_key: str
    model: str
    endpoint: str
    timeout: int = 60
    retry_count: int = 3
    temperature: float = 0.0
    max_tokens: int = 4096
    enabled: bool = True
    capabilities: tuple[str, ...] = ()
