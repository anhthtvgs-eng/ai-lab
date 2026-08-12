"""Enterprise provider metrics."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime


@dataclass(slots=True)
class ProviderMetrics:
    """Provider runtime metrics."""

    provider_name: str

    runtime_instance_identity: str | None = None

    total_requests: int = 0

    successful_requests: int = 0

    failed_requests: int = 0

    total_latency_ms: float = 0.0

    average_latency_ms: float = 0.0

    total_tokens: int | None = None

    last_updated: datetime = datetime.now(UTC)

    @staticmethod
    def create(
        provider_name: str,
        *,
        runtime_instance_identity: str | None = None,
    ) -> ProviderMetrics:
        """Create metrics object."""

        return ProviderMetrics(
            provider_name=provider_name,
            runtime_instance_identity=runtime_instance_identity,
            last_updated=datetime.now(UTC),
        )

    def record_success(
        self,
        latency_ms: float,
        tokens: int | None = None,
    ) -> None:
        """Record successful request."""

        self.total_requests += 1
        self.successful_requests += 1
        self.total_latency_ms += latency_ms
        if tokens is not None:
            if self.total_tokens is None:
                self.total_tokens = tokens
            else:
                self.total_tokens += tokens

        self.average_latency_ms = self.total_latency_ms / self.total_requests

        self.last_updated = datetime.now(UTC)

    def record_failure(
        self,
        latency_ms: float,
    ) -> None:
        """Record failed request."""

        self.total_requests += 1
        self.failed_requests += 1
        self.total_latency_ms += latency_ms

        self.average_latency_ms = self.total_latency_ms / self.total_requests

        self.last_updated = datetime.now(UTC)

    @property
    def success_rate(self) -> float:
        """Return success rate."""

        if self.total_requests == 0:
            return 0.0

        return self.successful_requests / self.total_requests

    @property
    def error_rate(self) -> float:
        """Return error rate."""

        if self.total_requests == 0:
            return 0.0

        return self.failed_requests / self.total_requests
