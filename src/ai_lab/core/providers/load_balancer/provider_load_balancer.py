"""Enterprise provider load balancer."""

from __future__ import annotations

from random import choice

from ai_lab.core.providers.analyzer.provider_performance_analyzer import (
    ProviderPerformanceAnalyzer,
)
from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics


class ProviderLoadBalancer:
    """Provider load balancer."""

    def best(
        self,
        providers: list[ProviderMetrics],
    ) -> ProviderMetrics:
        """Return best provider."""

        ranking = ProviderPerformanceAnalyzer.rank(
            providers,
        )

        return ranking[0]

    def random(
        self,
        providers: list[ProviderMetrics],
    ) -> ProviderMetrics:
        """Return random provider."""

        return choice(
            providers,
        )

    def round_robin(
        self,
        providers: list[ProviderMetrics],
    ) -> ProviderMetrics:
        """Round robin selection."""

        if not hasattr(
            self,
            "_index",
        ):
            self._index = 0

        provider = providers[
            self._index
            % len(
                providers,
            )
        ]

        self._index += 1

        return provider
