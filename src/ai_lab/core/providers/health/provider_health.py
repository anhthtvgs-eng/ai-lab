"""Provider health information."""

from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum


class ProviderHealthOutcome(StrEnum):
    """Canonical outcome of one provider health observation."""

    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass(slots=True)
class ProviderHealth:
    provider_name: str

    runtime_instance_identity: str | None

    outcome: ProviderHealthOutcome

    latency_ms: float

    checked_at: datetime

    message: str = ""

    @classmethod
    def create(
        cls,
        provider_name: str,
        outcome: ProviderHealthOutcome,
        latency_ms: float,
        message: str = "",
        *,
        runtime_instance_identity: str | None = None,
    ) -> ProviderHealth:

        return cls(
            provider_name=provider_name,
            runtime_instance_identity=runtime_instance_identity,
            outcome=outcome,
            latency_ms=latency_ms,
            checked_at=datetime.now(UTC),
            message=message,
        )

    @property
    def healthy(self) -> bool:
        """Project the canonical outcome onto the legacy boolean contract."""

        return self.outcome is ProviderHealthOutcome.HEALTHY
