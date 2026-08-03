"""Enterprise provider health monitor."""

from time import perf_counter

from ai_lab.core.providers.base_provider import BaseProvider
from ai_lab.core.providers.health.provider_health import (
    ProviderHealth,
)


class ProviderHealthMonitor:
    """Monitor provider health."""

    def check(
        self,
        provider: BaseProvider,
    ) -> ProviderHealth:
        """Check provider."""

        started = perf_counter()

        healthy = provider.health_check()

        elapsed = (perf_counter() - started) * 1000

        return ProviderHealth.create(
            provider_name=provider.provider_name,
            healthy=healthy,
            latency_ms=elapsed,
        )
