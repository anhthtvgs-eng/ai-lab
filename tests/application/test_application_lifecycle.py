"""Application lifecycle tests."""

from __future__ import annotations

from dataclasses import dataclass
from types import SimpleNamespace
from typing import Any, cast

import pytest

from ai_lab.core.application.application import Application
from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.events.event_types import EventType
from ai_lab.core.exceptions.failure_decision import FailureDecision
from ai_lab.core.exceptions.failure_policy import FailurePolicy
from ai_lab.core.providers.health import (
    ProviderHealth,
    ProviderHealthMonitor,
    ProviderHealthOutcome,
)
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
)

_USE_BOUND_IDENTITY = object()
_USE_PROVIDER_NAME = object()


@dataclass
class FakeEventPublisher:
    """Fake application event publisher."""

    events: list[Any]

    def publish(self, event: Any) -> None:
        """Record published event."""
        self.events.append(event)


class FakeLifecycleManager:
    """Fake provider lifecycle manager."""

    def __init__(
        self,
        health: dict[str, bool] | None = None,
        timeline: list[str] | None = None,
    ) -> None:
        self._health = health or {"Mock": True}
        self._timeline = timeline
        self.calls: list[str] = []

    def initialize_all(self) -> None:
        """Record initialize operation."""
        self.calls.append("initialize_all")
        if self._timeline is not None:
            self._timeline.append("initialize_all")

    def start_all(self) -> None:
        """Record start operation."""
        self.calls.append("start_all")
        if self._timeline is not None:
            self._timeline.append("start_all")

    def stop_all(self) -> None:
        """Record stop operation."""
        self.calls.append("stop_all")

    def shutdown_all(self) -> None:
        """Record shutdown operation."""
        self.calls.append("shutdown_all")

    def health_all(self) -> dict[str, bool]:
        """Record health operation and return health state."""
        self.calls.append("health_all")
        return self._health


class FakeProvider:
    """Provider reference used by canonical Application readiness tests."""

    @property
    def provider_name(self) -> str:
        """Return the logical provider identity."""

        return "Mock"


class FakeHealthMonitor:
    """Return deterministic canonical Health observations."""

    def __init__(
        self,
        *,
        outcome: ProviderHealthOutcome = ProviderHealthOutcome.HEALTHY,
        observation_identity: str | None | object = _USE_BOUND_IDENTITY,
        observation_provider_name: str | object = _USE_PROVIDER_NAME,
        timeline: list[str] | None = None,
    ) -> None:
        self._outcome = outcome
        self._observation_identity = observation_identity
        self._observation_provider_name = observation_provider_name
        self._timeline = timeline
        self.calls: list[tuple[Any, str]] = []

    def check(
        self,
        provider: Any,
        *,
        runtime_instance_identity: str | None = None,
    ) -> ProviderHealth:
        """Record and return one configured canonical observation."""

        assert runtime_instance_identity is not None
        self.calls.append((provider, runtime_instance_identity))

        if self._timeline is not None:
            self._timeline.append("canonical_health")

        observation_identity = (
            runtime_instance_identity
            if self._observation_identity is _USE_BOUND_IDENTITY
            else cast(str | None, self._observation_identity)
        )
        observation_provider_name = (
            provider.provider_name
            if self._observation_provider_name is _USE_PROVIDER_NAME
            else cast(str, self._observation_provider_name)
        )

        return ProviderHealth.create(
            provider_name=observation_provider_name,
            runtime_instance_identity=observation_identity,
            outcome=self._outcome,
            latency_ms=0.1,
        )


class FakeContainer:
    """Fake application dependency container."""

    def __init__(
        self,
        publisher: FakeEventPublisher,
        lifecycle_manager: FakeLifecycleManager,
        runtime_bindings: tuple[Any, ...],
        health_monitor: Any,
    ) -> None:
        self._publisher = publisher
        self._lifecycle_manager = lifecycle_manager
        self._runtime_bindings = runtime_bindings
        self._health_monitor = health_monitor
        self._router = object()

    def resolve(self, name: str) -> Any:
        """Resolve fake application dependencies."""
        if name == "publisher":
            return self._publisher

        if name == "provider_lifecycle_manager":
            return self._lifecycle_manager

        if name == "provider_runtime_bindings":
            return self._runtime_bindings

        if name == "provider_health_monitor":
            return self._health_monitor

        if name == "provider_router":
            return self._router

        raise ValueError(f"Unknown dependency: {name}")


def create_test_application(
    monkeypatch: pytest.MonkeyPatch,
    *,
    health: dict[str, bool] | None = None,
    outcome: ProviderHealthOutcome = ProviderHealthOutcome.HEALTHY,
    runtime_bindings: tuple[Any, ...] | None = None,
    observation_identity: str | None | object = _USE_BOUND_IDENTITY,
    observation_provider_name: str | object = _USE_PROVIDER_NAME,
    health_monitor: Any | None = None,
    timeline: list[str] | None = None,
) -> tuple[
    Application,
    FakeLifecycleManager,
    FakeEventPublisher,
    Any,
]:
    """Create an Application with fake dependencies."""

    publisher = FakeEventPublisher(events=[])
    lifecycle_manager = FakeLifecycleManager(
        health=health,
        timeline=timeline,
    )

    provider = FakeProvider()

    if runtime_bindings is None:
        runtime_bindings = (
            ProviderRuntimeBinding(  # type: ignore[arg-type]
                provider=provider,
                runtime_instance_identity="opaque-runtime-A",
            ),
        )

    monitor = health_monitor or FakeHealthMonitor(
        outcome=outcome,
        observation_identity=observation_identity,
        observation_provider_name=observation_provider_name,
        timeline=timeline,
    )

    container = FakeContainer(
        publisher=publisher,
        lifecycle_manager=lifecycle_manager,
        runtime_bindings=runtime_bindings,
        health_monitor=monitor,
    )

    monkeypatch.setattr(
        "ai_lab.core.application.application.create_container",
        lambda: container,
    )

    app = Application()

    return (
        app,
        lifecycle_manager,
        publisher,
        monitor,
    )


def test_application_initial_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application starts in CREATED state."""

    app, _, _, _ = create_test_application(monkeypatch)

    assert app.state == ApplicationState.CREATED


def test_application_start_lifecycle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application starts providers and reaches RUNNING state."""

    app, lifecycle_manager, publisher, monitor = create_test_application(
        monkeypatch,
    )

    app.start()

    assert app.state == ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
    ]
    assert len(monitor.calls) == 1

    assert len(publisher.events) == 1

    event = publisher.events[0]

    assert event.event_type == EventType.APPLICATION_STARTED
    assert event.payload == {
        "state": ApplicationState.RUNNING.value,
    }


def test_application_stop_lifecycle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application stops providers and reaches STOPPED state."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
    )

    app.start()

    publisher.events.clear()
    lifecycle_manager.calls.clear()

    app.stop()

    assert app.state == ApplicationState.STOPPED

    assert lifecycle_manager.calls == [
        "stop_all",
        "shutdown_all",
    ]

    assert len(publisher.events) == 1

    event = publisher.events[0]

    assert event.event_type == EventType.APPLICATION_STOPPED
    assert event.payload == {
        "state": ApplicationState.STOPPED.value,
    }


def test_application_complete_lifecycle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application executes complete start and stop lifecycle."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
    )

    app.start()
    app.stop()

    assert app.state == ApplicationState.STOPPED

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
        "stop_all",
        "shutdown_all",
    ]

    assert [event.event_type for event in publisher.events] == [
        EventType.APPLICATION_STARTED,
        EventType.APPLICATION_STOPPED,
    ]


def test_application_rejects_unhealthy_provider(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application does not enter RUNNING when provider is unhealthy."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
        outcome=ProviderHealthOutcome.UNHEALTHY,
    )

    with pytest.raises(
        RuntimeError,
    ):
        app.start()

    assert app.state != ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
    ]

    assert publisher.events == []


def test_application_rejects_unknown_provider_health(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application fails closed when canonical Health is UNKNOWN."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
        outcome=ProviderHealthOutcome.UNKNOWN,
    )

    with pytest.raises(RuntimeError):
        app.start()

    assert app.state != ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
    ]

    assert publisher.events == []


def test_application_does_not_use_lifecycle_health_as_authoritative_readiness(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Canonical Health, not lifecycle Boolean health, decides readiness."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
        health={"Mock": False},
        outcome=ProviderHealthOutcome.HEALTHY,
    )

    app.start()

    assert app.state == ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
    ]

    assert len(publisher.events) == 1


def test_application_rejects_empty_runtime_binding_composition(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application readiness requires at least one runtime binding."""

    app, lifecycle_manager, publisher, monitor = create_test_application(
        monkeypatch,
        runtime_bindings=(),
    )

    with pytest.raises(RuntimeError):
        app.start()

    assert app.state != ApplicationState.RUNNING
    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
    ]
    assert monitor.calls == []
    assert publisher.events == []


def test_application_rejects_missing_runtime_identity_before_observation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A missing binding identity fails closed before canonical observation."""

    invalid_binding = SimpleNamespace(
        provider=FakeProvider(),
        runtime_instance_identity=None,
    )
    app, _, publisher, monitor = create_test_application(
        monkeypatch,
        runtime_bindings=(invalid_binding,),
    )

    with pytest.raises(RuntimeError):
        app.start()

    assert monitor.calls == []
    assert publisher.events == []


def test_application_rejects_runtime_identity_mismatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Canonical observation identity must match its runtime binding."""

    app, _, publisher, _ = create_test_application(
        monkeypatch,
        observation_identity="different-runtime",
    )

    with pytest.raises(RuntimeError):
        app.start()

    assert app.state != ApplicationState.RUNNING
    assert publisher.events == []


def test_application_rejects_logical_provider_identity_mismatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Canonical observation logical identity must match the bound provider."""

    app, _, publisher, _ = create_test_application(
        monkeypatch,
        observation_provider_name="DifferentProvider",
    )

    with pytest.raises(RuntimeError):
        app.start()

    assert app.state != ApplicationState.RUNNING
    assert publisher.events == []


def test_application_evaluates_canonical_readiness_after_lifecycle_start(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Lifecycle initialization and start precede canonical observation."""

    timeline: list[str] = []
    app, _, _, _ = create_test_application(
        monkeypatch,
        timeline=timeline,
    )

    app.start()

    assert timeline == [
        "initialize_all",
        "start_all",
        "canonical_health",
    ]


def test_application_probe_failure_is_sanitized_and_does_not_publish_started(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A raw probe failure becomes failed readiness without secret exposure."""

    class FailingProbeProvider:
        @property
        def provider_name(self) -> str:
            return "Mock"

        def health_check(self) -> bool:
            raise RuntimeError("synthetic-secret-marker")

    provider = FailingProbeProvider()
    binding = ProviderRuntimeBinding(  # type: ignore[arg-type]
        provider=provider,
        runtime_instance_identity="opaque-runtime-A",
    )
    app, _, publisher, _ = create_test_application(
        monkeypatch,
        runtime_bindings=(binding,),
        health_monitor=ProviderHealthMonitor(),
    )

    with pytest.raises(RuntimeError) as error_info:
        app.start()

    assert "synthetic-secret-marker" not in str(error_info.value)
    assert app.state != ApplicationState.RUNNING
    assert publisher.events == []


def test_application_continue_policy_does_not_raise(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application continues when failure policy is CONTINUE."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
    )

    error = RuntimeError("simulated provider failure")

    def fail_initialize_all() -> None:
        raise error

    monkeypatch.setattr(
        lifecycle_manager,
        "initialize_all",
        fail_initialize_all,
    )

    monkeypatch.setattr(
        "ai_lab.core.application.application.FailurePolicyManager.resolve",
        lambda _: FailureDecision(
            policy=FailurePolicy.CONTINUE,
        ),
    )

    app.start()

    assert app.state == ApplicationState.STARTING

    assert lifecycle_manager.calls == []

    assert publisher.events == []


def test_application_retry_policy_reraises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application re-raises when failure policy is RETRY."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
    )

    error = RuntimeError("simulated retryable failure")

    def fail_initialize_all() -> None:
        raise error

    monkeypatch.setattr(
        lifecycle_manager,
        "initialize_all",
        fail_initialize_all,
    )

    monkeypatch.setattr(
        "ai_lab.core.application.application.FailurePolicyManager.resolve",
        lambda _: FailureDecision(
            policy=FailurePolicy.RETRY,
            retry=True,
            retry_count=3,
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="simulated retryable failure",
    ):
        app.start()

    assert app.state == ApplicationState.STARTING
    assert publisher.events == []


def test_application_shutdown_policy_stops_application(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application transitions to STOPPED when shutdown is requested."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
    )

    error = RuntimeError("simulated shutdown failure")

    def fail_initialize_all() -> None:
        raise error

    monkeypatch.setattr(
        lifecycle_manager,
        "initialize_all",
        fail_initialize_all,
    )

    monkeypatch.setattr(
        "ai_lab.core.application.application.FailurePolicyManager.resolve",
        lambda _: FailureDecision(
            policy=FailurePolicy.SHUTDOWN,
            shutdown=True,
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="simulated shutdown failure",
    ):
        app.start()

    assert app.state == ApplicationState.STOPPED
    assert publisher.events == []


def test_application_panic_policy_reraises(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application re-raises unexpected failures under PANIC policy."""

    app, lifecycle_manager, publisher, _ = create_test_application(
        monkeypatch,
    )

    error = RuntimeError("simulated panic failure")

    def fail_initialize_all() -> None:
        raise error

    monkeypatch.setattr(
        lifecycle_manager,
        "initialize_all",
        fail_initialize_all,
    )

    monkeypatch.setattr(
        "ai_lab.core.application.application.FailurePolicyManager.resolve",
        lambda _: FailureDecision(
            policy=FailurePolicy.PANIC,
            shutdown=True,
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="simulated panic failure",
    ):
        app.start()

    assert app.state == ApplicationState.STARTING
    assert publisher.events == []
