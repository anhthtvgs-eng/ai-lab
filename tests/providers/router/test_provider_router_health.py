"""D-019 canonical Health tests for the provider router."""

from __future__ import annotations

from collections.abc import Callable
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
from ai_lab.core.providers.runtime.provider_runtime_access import ProviderRuntimeAccess
from ai_lab.core.providers.telemetry.provider_metrics_collector import (
    ProviderMetricsCollector,
)


class ConstructorBombProvider(BaseProvider):
    """Prove canonical Health never constructs through Registry."""

    def __init__(self) -> None:
        raise AssertionError("Registry construction is forbidden")

    @property
    def provider_name(self) -> str:
        return "Bomb"

    @property
    def provider_type(self) -> str:
        return "test"

    def initialize(self) -> None:
        raise AssertionError("Lifecycle is forbidden")

    def shutdown(self) -> None:
        raise AssertionError("Lifecycle is forbidden")

    def health_check(self) -> bool:
        raise AssertionError("Registry provider probe is forbidden")

    def generate(self, prompt: str, **kwargs: Any) -> str:
        raise AssertionError("Execution is forbidden")


def _observation(
    *,
    provider_name: str = "Mock",
    runtime_identity: str = "runtime-A",
    outcome: ProviderHealthOutcome = ProviderHealthOutcome.HEALTHY,
) -> ProviderHealth:
    return ProviderHealth.create(
        provider_name,
        outcome,
        1.0,
        runtime_instance_identity=runtime_identity,
    )


def _router(
    acquire_health: Callable[[], ProviderHealthAccess],
    *,
    metrics: ProviderMetricsCollector | None = None,
) -> ProviderRouter:
    registry = ProviderRegistry()
    registry.register("Bomb", ConstructorBombProvider)

    return ProviderRouter(
        registry=registry,
        health_monitor=ProviderHealthMonitor(),
        metrics=metrics or ProviderMetricsCollector(),
        load_balancer=ProviderLoadBalancer(),
        failover=ProviderFailoverManager(),
        acquire_runtime=lambda: ProviderRuntimeAccess(
            "Mock",
            "runtime-A",
            lambda prompt, **kwargs: prompt,
        ),
        acquire_health=acquire_health,
    )


def test_health_uses_separate_access_once_and_returns_eager_result() -> None:
    observation = _observation()
    calls = 0

    def observe() -> ProviderHealth:
        nonlocal calls
        calls += 1
        return observation

    router = _router(
        lambda: ProviderHealthAccess("Mock", "runtime-A", observe),
    )

    assert router.health() is observation
    assert calls == 1


def test_health_returns_running_unhealthy_observation() -> None:
    observation = _observation(outcome=ProviderHealthOutcome.UNHEALTHY)
    router = _router(
        lambda: ProviderHealthAccess("Mock", "runtime-A", lambda: observation),
    )

    assert router.health() is observation
    assert router.health().healthy is False


def test_health_probe_unknown_remains_canonical_result() -> None:
    observation = _observation(outcome=ProviderHealthOutcome.UNKNOWN)
    router = _router(
        lambda: ProviderHealthAccess("Mock", "runtime-A", lambda: observation),
    )

    assert router.health().outcome is ProviderHealthOutcome.UNKNOWN


def test_health_sanitizes_acquisition_exception() -> None:
    def fail() -> ProviderHealthAccess:
        raise RuntimeError("synthetic-secret-marker")

    with pytest.raises(RuntimeError) as error:
        _router(fail).health()

    assert str(error.value) == "Provider Health acquisition failed."
    assert "synthetic-secret-marker" not in str(error.value)
    assert error.value.__cause__ is None


def test_health_rejects_malformed_access_without_fallback() -> None:
    with pytest.raises(RuntimeError, match="Provider Health acquisition failed"):
        _router(lambda: object()).health()  # type: ignore[arg-type,return-value]


def test_health_sanitizes_observation_exception() -> None:
    def fail() -> ProviderHealth:
        raise RuntimeError("synthetic-secret-marker")

    access = ProviderHealthAccess("Mock", "runtime-A", fail)

    with pytest.raises(RuntimeError) as error:
        _router(lambda: access).health()

    assert str(error.value) == "Provider Health observation failed."
    assert "synthetic-secret-marker" not in str(error.value)
    assert error.value.__cause__ is None


def test_health_rejects_non_health_result() -> None:
    access = ProviderHealthAccess(
        "Mock",
        "runtime-A",
        lambda: object(),  # type: ignore[arg-type,return-value]
    )

    with pytest.raises(RuntimeError, match="Provider Health observation failed"):
        _router(lambda: access).health()


@pytest.mark.parametrize(
    ("provider_name", "runtime_identity"),
    [("Other", "runtime-A"), ("Mock", "runtime-B")],
)
def test_health_rejects_identity_mismatch(
    provider_name: str,
    runtime_identity: str,
) -> None:
    observation = _observation(
        provider_name=provider_name,
        runtime_identity=runtime_identity,
    )
    access = ProviderHealthAccess("Mock", "runtime-A", lambda: observation)

    with pytest.raises(RuntimeError, match="Provider Health observation failed"):
        _router(lambda: access).health()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("provider_name", " "),
        ("runtime_instance_identity", None),
        ("outcome", "healthy"),
        ("latency_ms", -1.0),
        ("checked_at", None),
        ("message", None),
    ],
)
def test_health_rejects_structurally_malformed_result(
    field: str,
    value: object,
) -> None:
    observation = _observation()
    setattr(observation, field, value)
    access = ProviderHealthAccess("Mock", "runtime-A", lambda: observation)

    with pytest.raises(RuntimeError, match="Provider Health observation failed"):
        _router(lambda: access).health()


def test_health_does_not_mutate_metrics() -> None:
    metrics = ProviderMetricsCollector()
    observation = _observation()
    router = _router(
        lambda: ProviderHealthAccess("Mock", "runtime-A", lambda: observation),
        metrics=metrics,
    )

    router.health()

    assert metrics.providers() == []
