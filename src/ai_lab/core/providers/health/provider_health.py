"""Provider health information."""

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(slots=True)
class ProviderHealth:
    provider_name: str

    healthy: bool

    latency_ms: float

    checked_at: datetime

    message: str = ""

    @classmethod
    def create(
        cls,
        provider_name: str,
        healthy: bool,
        latency_ms: float,
        message: str = "",
    ) -> ProviderHealth:

        return cls(
            provider_name=provider_name,
            healthy=healthy,
            latency_ms=latency_ms,
            checked_at=datetime.now(UTC),
            message=message,
        )
