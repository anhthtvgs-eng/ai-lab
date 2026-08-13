"""D-018 canonical Metrics composition tests for the provider router."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from typing import Any

import pytest

from ai_lab.core.providers.health.provider_health import (
    ProviderHealth,
    ProviderHealthOutcome,
)
from ai_lab.core.providers.health.provider_health_access import ProviderHealthAccess
from ai_lab.core.providers.router.provider_router import ProviderRouter
from ai_lab.core.providers.runtime.provider_runtime_access import ProviderRuntimeAccess
from ai_lab.core.providers.telemetry.provider_metrics_collector import (
    ProviderMetricsCollector,
)


class SequenceClock:
    """Return deterministic monotonic readings in sequence."""

    def __init__(self, *readings: float) -> None:
        self._readings: Iterator[float] = iter(readings)
        self.calls = 0

    def __call__(self) -> float:
        self.calls += 1
        return next(self._readings)


class RecordingCollector(ProviderMetricsCollector):
    """Count canonical mutation attempts and optionally reject them."""

    def __init__(self, *, fail: bool = False) -> None:
        super().__init__()
        self.fail = fail
        self.success_calls = 0
        self.failure_calls = 0

    def record_success(
        self,
        provider_name: str,
        latency_ms: float,
        tokens: int | None = None,
        *,
        runtime_instance_identity: str | None = None,
    ) -> None:
        self.success_calls += 1
        if self.fail:
            raise RuntimeError("synthetic-metrics-secret-marker")
        super().record_success(
            provider_name,
            latency_ms,
            tokens,
            runtime_instance_identity=runtime_instance_identity,
        )

    def record_failure(
        self,
        provider_name: str,
        latency_ms: float,
        *,
        runtime_instance_identity: str | None = None,
    ) -> None:
        self.failure_calls += 1
        if self.fail:
            raise RuntimeError("synthetic-metrics-secret-marker")
        super().record_failure(
            provider_name,
            latency_ms,
            runtime_instance_identity=runtime_instance_identity,
        )


class ForbiddenCollaborator:
    """Fail if the authoritative route path touches a deferred collaborator."""

    def __getattr__(self, name: str) -> Any:
        raise AssertionError(f"Router touched deferred collaborator: {name}")


def _router(
    acquire_runtime: Callable[[], ProviderRuntimeAccess],
    collector: ProviderMetricsCollector,
    clock: Callable[[], float],
) -> ProviderRouter:
    forbidden = ForbiddenCollaborator()
    return ProviderRouter(
        registry=forbidden,  # type: ignore[arg-type]
        health_monitor=forbidden,  # type: ignore[arg-type]
        metrics=collector,
        load_balancer=forbidden,  # type: ignore[arg-type]
        failover=forbidden,  # type: ignore[arg-type]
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
        clock=clock,
    )


def _access(
    execute: Callable[..., Any],
    *,
    provider_name: str = "provider-a",
    runtime_identity: str = "runtime-A",
) -> ProviderRuntimeAccess:
    return ProviderRuntimeAccess(
        logical_provider_identity=provider_name,
        runtime_instance_identity=runtime_identity,
        execute_operation=execute,
    )


def test_route_success_records_exact_pair_once_with_execution_latency() -> None:
    collector = RecordingCollector()
    clock = SequenceClock(10.000, 10.125)
    result = object()
    router = _router(lambda: _access(lambda prompt, **kwargs: result), collector, clock)

    returned = router.route("bridge", temperature=0)

    metrics = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )
    assert returned is result
    assert collector.success_calls == 1
    assert collector.failure_calls == 0
    assert metrics.total_requests == 1
    assert metrics.successful_requests == 1
    assert metrics.failed_requests == 0
    assert metrics.total_latency_ms == pytest.approx(125.0)
    assert metrics.total_tokens is None
    assert clock.calls == 2


def test_route_failure_records_exact_pair_once_and_preserves_sanitized_error() -> None:
    collector = RecordingCollector()
    clock = SequenceClock(20.000, 20.075)

    def fail(prompt: str, **kwargs: Any) -> None:
        raise RuntimeError("synthetic-provider-secret-marker")

    router = _router(lambda: _access(fail), collector, clock)

    with pytest.raises(RuntimeError) as captured:
        router.route("bridge", secret="must-not-be-recorded")

    metrics = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )
    assert str(captured.value) == "Provider runtime execution failed."
    assert "synthetic-provider-secret-marker" not in str(captured.value)
    assert collector.success_calls == 0
    assert collector.failure_calls == 1
    assert metrics.total_requests == 1
    assert metrics.successful_requests == 0
    assert metrics.failed_requests == 1
    assert metrics.total_latency_ms == pytest.approx(75.0)
    assert clock.calls == 2


@pytest.mark.parametrize("malformed", [None, object(), "provider-a"])
def test_acquisition_or_malformed_access_records_nothing_and_does_not_read_clock(
    malformed: object,
) -> None:
    collector = RecordingCollector()
    clock = SequenceClock()

    def acquire() -> ProviderRuntimeAccess:
        if malformed is None:
            raise RuntimeError("synthetic-acquisition-secret-marker")
        return malformed  # type: ignore[return-value]

    router = _router(acquire, collector, clock)

    with pytest.raises(RuntimeError, match="Provider runtime acquisition failed"):
        router.route("bridge")

    assert collector.success_calls == 0
    assert collector.failure_calls == 0
    assert collector.providers() == []
    assert clock.calls == 0


@pytest.mark.parametrize("result", [None, False, 0, "", []])
def test_falsey_normal_return_is_recorded_as_success(result: object) -> None:
    collector = RecordingCollector()
    router = _router(
        lambda: _access(lambda prompt, **kwargs: result),
        collector,
        SequenceClock(1.0, 1.001),
    )

    returned = router.route("bridge")

    assert returned is result
    assert collector.success_calls == 1
    assert collector.failure_calls == 0


def test_success_metrics_failure_returns_original_result_without_retry() -> None:
    collector = RecordingCollector(fail=True)
    result = object()
    execution_calls = 0

    def execute(prompt: str, **kwargs: Any) -> object:
        nonlocal execution_calls
        execution_calls += 1
        return result

    router = _router(
        lambda: _access(execute),
        collector,
        SequenceClock(1.0, 1.1),
    )

    returned = router.route("private-prompt", private_kwarg="private-value")

    assert returned is result
    assert execution_calls == 1
    assert collector.success_calls == 1
    assert collector.failure_calls == 0


def test_execution_and_metrics_failure_preserves_sanitized_execution_error() -> None:
    collector = RecordingCollector(fail=True)

    def execute(prompt: str, **kwargs: Any) -> None:
        raise RuntimeError("synthetic-provider-secret-marker")

    router = _router(
        lambda: _access(execute),
        collector,
        SequenceClock(1.0, 1.1),
    )

    with pytest.raises(RuntimeError) as captured:
        router.route("private-prompt", private_kwarg="private-value")

    message = str(captured.value)
    assert message == "Provider runtime execution failed."
    assert "synthetic-provider-secret-marker" not in message
    assert "synthetic-metrics-secret-marker" not in message
    assert collector.success_calls == 0
    assert collector.failure_calls == 1


def test_same_pair_accumulates_sequential_calls_without_payload_capture() -> None:
    collector = RecordingCollector()
    results = iter(("first-private-result", "second-private-result"))
    router = _router(
        lambda: _access(lambda prompt, **kwargs: next(results)),
        collector,
        SequenceClock(1.0, 1.01, 2.0, 2.02),
    )

    router.route("first-private-prompt", private_kwarg="first-private-value")
    router.route("second-private-prompt", private_kwarg="second-private-value")

    metrics = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )
    assert metrics.total_requests == 2
    assert metrics.successful_requests == 2
    assert metrics.total_latency_ms == pytest.approx(30.0)
    assert metrics.total_tokens is None
    for forbidden in ("prompt", "response", "result", "kwargs"):
        assert not hasattr(metrics, forbidden)


def test_correlation_pairs_remain_isolated() -> None:
    collector = RecordingCollector()
    accesses = iter(
        (
            _access(lambda prompt, **kwargs: "a1"),
            _access(
                lambda prompt, **kwargs: "a2",
                runtime_identity="runtime-B",
            ),
            _access(
                lambda prompt, **kwargs: "b1",
                provider_name="provider-b",
            ),
        ),
    )
    router = _router(
        lambda: next(accesses),
        collector,
        SequenceClock(1.0, 1.01, 2.0, 2.01, 3.0, 3.01),
    )

    router.route("one")
    router.route("two")
    router.route("three")

    assert (
        collector.metrics(
            "provider-a",
            runtime_instance_identity="runtime-A",
        ).total_requests
        == 1
    )
    assert (
        collector.metrics(
            "provider-a",
            runtime_instance_identity="runtime-B",
        ).total_requests
        == 1
    )
    assert (
        collector.metrics(
            "provider-b",
            runtime_instance_identity="runtime-A",
        ).total_requests
        == 1
    )
