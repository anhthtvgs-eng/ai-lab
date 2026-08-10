"""Enterprise provider health monitor."""

from time import perf_counter

from ai_lab.core.providers.base_provider import BaseProvider
from ai_lab.core.providers.health.provider_health import (
    ProviderHealth,
    ProviderHealthOutcome,
)


class ProviderHealthMonitor:
    """Monitor provider health."""

    def check(
        self,
        provider: BaseProvider,
        *,
        runtime_instance_identity: str | None = None,
    ) -> ProviderHealth:
        """Check provider."""

        started = perf_counter()

        try:
            healthy = provider.health_check()
        except Exception:
            outcome = ProviderHealthOutcome.UNKNOWN
            message = "Provider health probe failed."
        else:
            outcome = (
                ProviderHealthOutcome.HEALTHY
                if healthy
                else ProviderHealthOutcome.UNHEALTHY
            )
            message = ""

        elapsed = (perf_counter() - started) * 1000

        return ProviderHealth.create(
            provider_name=provider.provider_name,
            runtime_instance_identity=runtime_instance_identity,
            outcome=outcome,
            latency_ms=elapsed,
            message=message,
        )
