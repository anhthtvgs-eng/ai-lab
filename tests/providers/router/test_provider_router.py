"""Integration tests for the enterprise provider router."""

from __future__ import annotations

from collections.abc import Callable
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
from ai_lab.core.providers.health.provider_health_access import ProviderHealthAccess
from ai_lab.core.providers.health.provider_health_monitor import (
    ProviderHealthMonitor,
)
from ai_lab.core.providers.load_balancer.provider_load_balancer import (
    ProviderLoadBalancer,
)
from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics
from ai_lab.core.providers.registry.provider_registry import ProviderRegistry
from ai_lab.core.providers.router.provider_router import ProviderRouter
from ai_lab.core.providers.runtime.provider_runtime_access import (
    ProviderRuntimeAccess,
)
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
    *,
    acquire_runtime: Callable[[], ProviderRuntimeAccess] | None = None,
) -> ProviderRouter:
    """Create a router using the enterprise provider components."""

    registry = ProviderRegistry()

    for provider_class in providers:
        provider_name = provider_class().provider_name

        registry.register(
            provider_name,
            provider_class,
        )

    execution_provider = providers[0]()

    acquire = acquire_runtime or (
        lambda: ProviderRuntimeAccess(
            logical_provider_identity=execution_provider.provider_name,
            runtime_instance_identity="router-test-runtime",
            execute_operation=execution_provider.generate,
        )
    )
    observation = ProviderHealth.create(
        execution_provider.provider_name,
        ProviderHealthOutcome.HEALTHY,
        0.0,
        runtime_instance_identity="router-test-runtime",
    )

    return ProviderRouter(
        registry=registry,
        health_monitor=ProviderHealthMonitor(),
        metrics=ProviderMetricsCollector(),
        load_balancer=ProviderLoadBalancer(),
        failover=ProviderFailoverManager(),
        acquire_runtime=acquire,
        acquire_health=lambda: ProviderHealthAccess(
            execution_provider.provider_name,
            "router-test-runtime",
            lambda: observation,
        ),
    )


def test_router_returns_eager_execution_result() -> None:
    """Router should return only the synchronous execution result."""

    router = create_router(
        [
            OpenAIProvider,
            ClaudeProvider,
        ],
    )

    result = router.route("bridge")

    assert result == "OpenAI: bridge"


def test_router_health_returns_canonical_result_with_boolean_projection() -> None:
    """Canonical Health retains subordinate Boolean compatibility."""

    router = create_router(
        [
            OpenAIProvider,
            UnhealthyClaudeProvider,
        ],
    )

    health = router.health()

    assert health.provider_name == "OpenAI"
    assert health.runtime_instance_identity == "router-test-runtime"
    assert health.healthy is True


def test_router_raises_when_acquisition_fails() -> None:
    """Router should fail closed when runtime acquisition fails."""

    def fail_acquisition() -> ProviderRuntimeAccess:
        raise RuntimeError("unavailable")

    router = create_router(
        [OpenAIProvider],
        acquire_runtime=fail_acquisition,
    )

    try:
        router.route("bridge")
    except RuntimeError as exc:
        assert str(exc) == "Provider runtime acquisition failed."
    else:
        raise AssertionError("Router should fail when acquisition fails")


def test_router_uses_performance_metrics() -> None:
    """Router should maintain provider metrics."""

    router = create_router(
        [
            OpenAIProvider,
            ClaudeProvider,
        ],
    )

    router.performance()

    metrics = router.metrics.summary()

    assert "openai" in metrics
    assert "claude" in metrics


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
