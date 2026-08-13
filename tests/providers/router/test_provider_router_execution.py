"""D-017 execution-boundary tests for the provider router."""

from typing import Any

import pytest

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
from ai_lab.core.providers.registry.provider_registry import ProviderRegistry
from ai_lab.core.providers.router.provider_router import ProviderRouter
from ai_lab.core.providers.runtime.provider_runtime_access import (
    ProviderRuntimeAccess,
)
from ai_lab.core.providers.telemetry.provider_metrics_collector import (
    ProviderMetricsCollector,
)


class ConstructorBombProvider(BaseProvider):
    """Provider class that proves Router never uses Registry construction."""

    def __init__(self) -> None:
        raise AssertionError("Router attempted direct construction")

    @property
    def provider_name(self) -> str:
        return "bomb"

    @property
    def provider_type(self) -> str:
        return "test"

    def initialize(self) -> None:
        raise AssertionError("Router invoked lifecycle")

    def shutdown(self) -> None:
        raise AssertionError("Router invoked lifecycle")

    def health_check(self) -> bool:
        raise AssertionError("Router invoked health")

    def generate(self, prompt: str, **kwargs: Any) -> str:
        raise AssertionError("Router invoked Registry provider")


def _router(acquire_runtime: Any) -> ProviderRouter:
    registry = ProviderRegistry()
    registry.register("bomb", ConstructorBombProvider)

    return ProviderRouter(
        registry=registry,
        health_monitor=ProviderHealthMonitor(),
        metrics=ProviderMetricsCollector(),
        load_balancer=ProviderLoadBalancer(),
        failover=ProviderFailoverManager(),
        acquire_runtime=acquire_runtime,
        acquire_health=lambda: ProviderHealthAccess(
            "provider-a",
            "runtime-A",
            lambda: ProviderHealth.create(
                "provider-a",
                ProviderHealthOutcome.HEALTHY,
                0.0,
                runtime_instance_identity="runtime-A",
            ),
        ),
    )


def test_route_executes_acquired_access_and_returns_only_eager_result() -> None:
    execution_calls: list[tuple[str, dict[str, Any]]] = []

    def execute(prompt: str, **kwargs: Any) -> object:
        execution_calls.append((prompt, kwargs))
        return {"result": "complete"}

    access = ProviderRuntimeAccess("provider-a", "runtime-A", execute)
    router = _router(lambda: access)

    result = router.route("bridge", temperature=0)

    assert result == {"result": "complete"}
    assert result is not access
    assert execution_calls == [("bridge", {"temperature": 0})]
    assert not hasattr(result, "initialize")
    assert not hasattr(result, "shutdown")


def test_acquisition_failure_never_falls_back_to_registry_construction() -> None:
    def fail_acquisition() -> ProviderRuntimeAccess:
        raise RuntimeError("No eligible provider runtime is available.")

    router = _router(fail_acquisition)

    with pytest.raises(RuntimeError, match="Provider runtime acquisition failed"):
        router.route("bridge")


def test_route_sanitizes_acquisition_failure() -> None:
    def fail_acquisition() -> ProviderRuntimeAccess:
        raise RuntimeError("synthetic-secret-marker")

    router = _router(fail_acquisition)

    with pytest.raises(RuntimeError) as captured:
        router.route("bridge")

    assert "synthetic-secret-marker" not in str(captured.value)


def test_route_sanitizes_execution_failure() -> None:
    def fail_execution(prompt: str, **kwargs: Any) -> object:
        raise RuntimeError("synthetic-secret-marker")

    router = _router(
        lambda: ProviderRuntimeAccess("provider-a", "runtime-A", fail_execution),
    )

    with pytest.raises(RuntimeError) as captured:
        router.route("bridge")

    assert "synthetic-secret-marker" not in str(captured.value)


def test_route_rejects_malformed_acquisition_result() -> None:
    router = _router(lambda: object())

    with pytest.raises(RuntimeError, match="Provider runtime acquisition failed"):
        router.route("bridge")
