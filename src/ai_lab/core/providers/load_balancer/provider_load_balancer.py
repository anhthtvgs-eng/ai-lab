"""Enterprise provider load balancer."""

from __future__ import annotations

from random import choice

from ai_lab.core.providers.analyzer.provider_performance_analyzer import (
    ProviderPerformanceAnalyzer,
)
from ai_lab.core.providers.load_balancer.provider_strategy import ProviderStrategy
from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics


class ProviderLoadBalancer:
    """Select providers using configurable load-balancing strategies."""

    def __init__(
        self,
        strategy: ProviderStrategy = ProviderStrategy.BEST,
    ) -> None:
        """Initialize the load balancer."""

        self._strategy = strategy
        self._index = 0

    @property
    def strategy(self) -> ProviderStrategy:
        """Return the active load-balancing strategy."""

        return self._strategy

    def set_strategy(
        self,
        strategy: ProviderStrategy,
    ) -> None:
        """Change the active load-balancing strategy."""

        self._strategy = strategy
        self._index = 0

    def select(
        self,
        providers: list[ProviderMetrics],
    ) -> ProviderMetrics:
        """Select a provider using the active strategy."""

        if not providers:
            raise ValueError("providers must not be empty")

        if self._strategy is ProviderStrategy.BEST:
            return self.best(providers)

        if self._strategy is ProviderStrategy.RANDOM:
            return self.random(providers)

        if self._strategy is ProviderStrategy.ROUND_ROBIN:
            return self.round_robin(providers)

        raise ValueError(
            f"Unsupported provider strategy: {self._strategy}",
        )

    def best(
        self,
        providers: list[ProviderMetrics],
    ) -> ProviderMetrics:
        """Return the highest-ranked provider."""

        if not providers:
            raise ValueError("providers must not be empty")

        ranking = ProviderPerformanceAnalyzer.rank(
            providers,
        )

        return ranking[0]

    def random(
        self,
        providers: list[ProviderMetrics],
    ) -> ProviderMetrics:
        """Return a randomly selected provider."""

        if not providers:
            raise ValueError("providers must not be empty")

        return choice(providers)

    def round_robin(
        self,
        providers: list[ProviderMetrics],
    ) -> ProviderMetrics:
        """Return the next provider in round-robin order."""

        if not providers:
            raise ValueError("providers must not be empty")

        provider = providers[
            self._index
            % len(
                providers,
            )
        ]

        self._index += 1

        return provider
