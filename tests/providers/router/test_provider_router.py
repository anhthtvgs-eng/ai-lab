"""Integration tests for the enterprise provider router."""

from __future__ import annotations

from typing import Any

from ai_lab.core.providers.analyzer.provider_performance_analyzer import (
    ProviderPerformanceAnalyzer,
)
from ai_lab.core.providers.base_provider import BaseProvider
from ai_lab.core.providers.failover.provider_failover_manager import (
    ProviderFailoverManager,
)
from ai_lab.core.providers.health.provider_health_monitor import (
    ProviderHealthMonitor,
)
from ai_lab.core.providers.load_balancer.provider_load_balancer import (
    ProviderLoadBalancer,
)
from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics
from ai_lab.core.providers.registry.provider_registry import ProviderRegistry
from ai_lab.core.providers.router.provider_router import ProviderRouter
from ai_lab.core.providers.telemetry.provider_metrics_collector import (
    ProviderMetricsCollector,
)


class TestProvider(BaseProvider):
    """Minimal provider implementation for router integration tests."""

    __test__ = False

    def __init__(
        self,
        name: str = "TestProvider",
        healthy: bool = True,
    ) -> None:
        self._name = name
        self._healthy = healthy
        self.initialized = False
        self.started = False

    @property
    def provider_name(self) -> str:
        """Return provider name."""

        return self._name

    @property
    def provider_type(self) -> str:
        """Return provider type."""

        return "test"

    def initialize(self) -> None:
        """Initialize provider."""

        self.initialized = True
        self.started = True

    def shutdown(self) -> None:
        """Shutdown provider."""

        self.started = False

    def health_check(self) -> bool:
        """Return provider health."""

        return self._healthy

    def generate(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> str:
        """Generate a deterministic test response."""

        return f"{self._name}: {prompt}"

    def set_health(
        self,
        healthy: bool,
    ) -> None:
        """Change provider health state."""

        self._healthy = healthy


class OpenAIProvider(TestProvider):
    """OpenAI test provider."""

    def __init__(self) -> None:
        super().__init__(
            name="OpenAI",
            healthy=True,
        )


class ClaudeProvider(TestProvider):
    """Claude test provider."""

    def __init__(self) -> None:
        super().__init__(
            name="Claude",
            healthy=True,
        )


class UnhealthyClaudeProvider(TestProvider):
    """Unhealthy Claude test provider."""

    def __init__(self) -> None:
        super().__init__(
            name="Claude",
            healthy=False,
        )


def create_router(
    providers: list[type[BaseProvider]],
) -> ProviderRouter:
    """Create a router using the enterprise provider components."""

    registry = ProviderRegistry()

    for provider_class in providers:
        provider_name = provider_class().provider_name

        registry.register(
            provider_name,
            provider_class,
        )

    return ProviderRouter(
        registry=registry,
        health_monitor=ProviderHealthMonitor(),
        metrics=ProviderMetricsCollector(),
        load_balancer=ProviderLoadBalancer(),
        failover=ProviderFailoverManager(),
    )


def test_router_returns_healthy_provider() -> None:
    """Router should return a healthy provider."""

    router = create_router(
        [
            OpenAIProvider,
            ClaudeProvider,
        ],
    )

    selected = router.route()

    assert selected.provider_name in {
        "OpenAI",
        "Claude",
    }


def test_router_excludes_unhealthy_provider() -> None:
    """Router should exclude an unhealthy provider."""

    router = create_router(
        [
            OpenAIProvider,
            UnhealthyClaudeProvider,
        ],
    )

    selected = router.route()

    assert selected.provider_name == "OpenAI"


def test_router_raises_when_no_provider_is_healthy() -> None:
    """Router should fail when no provider is healthy."""

    class UnhealthyOpenAIProvider(TestProvider):
        """Unhealthy OpenAI test provider."""

        def __init__(self) -> None:
            super().__init__(
                name="OpenAI",
                healthy=False,
            )

    router = create_router(
        [
            UnhealthyOpenAIProvider,
            UnhealthyClaudeProvider,
        ],
    )

    try:
        router.route()
    except RuntimeError as exc:
        assert str(exc) == "No healthy providers are available."
    else:
        raise AssertionError(
            "Router should raise RuntimeError when no provider is healthy",
        )


def test_router_uses_performance_metrics() -> None:
    """Router should maintain provider metrics."""

    router = create_router(
        [
            OpenAIProvider,
            ClaudeProvider,
        ],
    )

    selected = router.route()

    assert selected.provider_name in {
        "OpenAI",
        "Claude",
    }

    metrics = router.metrics.summary()

    assert "OpenAI" in metrics
    assert "Claude" in metrics


def test_provider_performance_analyzer_ranks_metrics() -> None:
    """Performance analyzer should rank provider metrics."""

    openai = ProviderMetrics.create("OpenAI")
    claude = ProviderMetrics.create("Claude")

    openai.record_success(
        latency_ms=100,
        tokens=500,
    )

    claude.record_success(
        latency_ms=300,
        tokens=500,
    )

    ranking = ProviderPerformanceAnalyzer.rank(
        [
            openai,
            claude,
        ],
    )

    assert ranking[0].provider_name == "OpenAI"


def test_router_components_are_connected() -> None:
    """Router should contain all enterprise routing components."""

    router = create_router(
        [
            OpenAIProvider,
        ],
    )

    assert isinstance(
        router.registry,
        ProviderRegistry,
    )

    assert isinstance(
        router.health_monitor,
        ProviderHealthMonitor,
    )

    assert isinstance(
        router.metrics,
        ProviderMetricsCollector,
    )

    assert isinstance(
        router.load_balancer,
        ProviderLoadBalancer,
    )

    assert isinstance(
        router.failover,
        ProviderFailoverManager,
    )
