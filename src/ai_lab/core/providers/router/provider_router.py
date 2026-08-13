"""Enterprise provider router."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from math import isfinite
from time import perf_counter
from typing import Any

from ai_lab.core.providers.analyzer.provider_performance_analyzer import (
    ProviderPerformanceAnalyzer,
)
from ai_lab.core.providers.base_provider import BaseProvider
from ai_lab.core.providers.failover.provider_failover_manager import (
    ProviderFailoverManager,
)
from ai_lab.core.providers.health.provider_health import (
    ProviderHealth,
    ProviderHealthOutcome,
)
from ai_lab.core.providers.health.provider_health_access import (
    ProviderHealthAccess,
    ProviderHealthAcquirer,
)
from ai_lab.core.providers.health.provider_health_monitor import (
    ProviderHealthMonitor,
)
from ai_lab.core.providers.load_balancer.provider_load_balancer import (
    ProviderLoadBalancer,
)
from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics
from ai_lab.core.providers.registry.provider_registry import ProviderRegistry
from ai_lab.core.providers.runtime.provider_runtime_access import (
    ProviderRuntimeAccess,
    ProviderRuntimeAcquirer,
)
from ai_lab.core.providers.telemetry.provider_metrics_collector import (
    ProviderMetricsCollector,
)


class ProviderRouter:
    """Route requests to the best currently available provider."""

    def __init__(
        self,
        registry: ProviderRegistry,
        health_monitor: ProviderHealthMonitor,
        metrics: ProviderMetricsCollector,
        load_balancer: ProviderLoadBalancer,
        failover: ProviderFailoverManager,
        acquire_runtime: ProviderRuntimeAcquirer,
        acquire_health: ProviderHealthAcquirer,
        clock: Callable[[], float] = perf_counter,
    ) -> None:
        """Initialize the provider router."""

        self._registry = registry
        self._health_monitor = health_monitor
        self._metrics = metrics
        self._load_balancer = load_balancer
        self._failover = failover
        self._acquire_runtime = acquire_runtime
        self._acquire_health = acquire_health
        self._clock = clock

    @property
    def registry(self) -> ProviderRegistry:
        """Return the provider registry."""

        return self._registry

    @property
    def health_monitor(self) -> ProviderHealthMonitor:
        """Return the provider health monitor."""

        return self._health_monitor

    @property
    def metrics(self) -> ProviderMetricsCollector:
        """Return the provider metrics collector."""

        return self._metrics

    @property
    def load_balancer(self) -> ProviderLoadBalancer:
        """Return the provider load balancer."""

        return self._load_balancer

    @property
    def failover(self) -> ProviderFailoverManager:
        """Return the provider failover manager."""

        return self._failover

    def _create_provider(
        self,
        provider_name: str,
    ) -> BaseProvider:
        """Create a provider instance from the registry."""

        provider_class = self._registry.get(
            provider_name,
        )

        provider = provider_class()

        if not isinstance(
            provider,
            BaseProvider,
        ):
            raise TypeError(
                f"Provider '{provider_name}' is not a BaseProvider.",
            )

        return provider

    def _healthy_provider_instances(
        self,
    ) -> dict[str, BaseProvider]:
        """Return healthy provider instances."""

        healthy: dict[str, BaseProvider] = {}

        for provider_name in self._registry.providers():
            self._failover.register(
                provider_name,
            )

            provider = self._create_provider(
                provider_name,
            )

            health = self._health_monitor.check(
                provider,
            )

            if health.healthy:
                healthy[provider.provider_name] = provider
                continue

            self._failover.mark_failed(
                provider_name,
                health.message or "Provider health check failed.",
            )

        return healthy

    def _available_metrics(
        self,
        providers: dict[str, BaseProvider],
    ) -> list[ProviderMetrics]:
        """Return metrics for healthy and available providers."""

        available_names = {name.lower() for name in self._failover.available()}

        metrics: list[ProviderMetrics] = []

        for provider_name in providers:
            if provider_name.lower() not in available_names:
                continue

            metrics.append(
                self._metrics.metrics(
                    provider_name,
                ),
            )

        return metrics

    def route(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> Any:
        """Execute synchronously through operation-scoped runtime access."""

        try:
            access = self._acquire_runtime()
        except Exception:
            raise RuntimeError("Provider runtime acquisition failed.") from None

        if not isinstance(access, ProviderRuntimeAccess):
            raise RuntimeError("Provider runtime acquisition failed.")

        started = self._clock()

        try:
            result = access.execute(prompt, **kwargs)
        except Exception:
            elapsed_ms = (self._clock() - started) * 1000.0

            try:
                self._metrics.record_failure(
                    access.logical_provider_identity,
                    latency_ms=elapsed_ms,
                    runtime_instance_identity=access.runtime_instance_identity,
                )
            except Exception:
                pass

            raise RuntimeError("Provider runtime execution failed.") from None

        elapsed_ms = (self._clock() - started) * 1000.0

        try:
            self._metrics.record_success(
                access.logical_provider_identity,
                latency_ms=elapsed_ms,
                tokens=None,
                runtime_instance_identity=access.runtime_instance_identity,
            )
        except Exception:
            pass

        return result

    def health(self) -> ProviderHealth:
        """Return canonical Health for the exact owner-bound runtime."""

        try:
            access = self._acquire_health()
        except Exception:
            raise RuntimeError("Provider Health acquisition failed.") from None

        if not isinstance(access, ProviderHealthAccess):
            raise RuntimeError("Provider Health acquisition failed.")

        try:
            observation = access.observe()
        except Exception:
            raise RuntimeError("Provider Health observation failed.") from None

        if not isinstance(observation, ProviderHealth):
            raise RuntimeError("Provider Health observation failed.")

        valid_shape = (
            isinstance(observation.provider_name, str)
            and bool(observation.provider_name.strip())
            and isinstance(observation.runtime_instance_identity, str)
            and bool(observation.runtime_instance_identity.strip())
            and isinstance(observation.outcome, ProviderHealthOutcome)
            and isinstance(observation.latency_ms, (int, float))
            and not isinstance(observation.latency_ms, bool)
            and isfinite(observation.latency_ms)
            and observation.latency_ms >= 0
            and isinstance(observation.checked_at, datetime)
            and isinstance(observation.message, str)
        )

        if not valid_shape:
            raise RuntimeError("Provider Health observation failed.")

        if (
            observation.provider_name != access.logical_provider_identity
            or observation.runtime_instance_identity != access.runtime_instance_identity
        ):
            raise RuntimeError("Provider Health observation failed.")

        return observation

    def performance(
        self,
    ) -> list[ProviderMetrics]:
        """Return providers ranked by current performance metrics."""

        metrics = [
            self._metrics.metrics(
                provider_name,
            )
            for provider_name in self._registry.providers()
        ]

        return ProviderPerformanceAnalyzer.rank(
            metrics,
        )
