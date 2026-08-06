"""Application lifecycle tests."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pytest

from ai_lab.core.application.application import Application
from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.events.event_types import EventType
from ai_lab.core.exceptions.failure_decision import FailureDecision
from ai_lab.core.exceptions.failure_policy import FailurePolicy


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
    ) -> None:
        self._health = health or {"Mock": True}
        self.calls: list[str] = []

    def initialize_all(self) -> None:
        """Record initialize operation."""
        self.calls.append("initialize_all")

    def start_all(self) -> None:
        """Record start operation."""
        self.calls.append("start_all")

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


class FakeContainer:
    """Fake application dependency container."""

    def __init__(
        self,
        publisher: FakeEventPublisher,
        lifecycle_manager: FakeLifecycleManager,
    ) -> None:
        self._publisher = publisher
        self._lifecycle_manager = lifecycle_manager

    def resolve(self, name: str) -> Any:
        """Resolve fake application dependencies."""
        if name == "publisher":
            return self._publisher

        if name == "provider_lifecycle_manager":
            return self._lifecycle_manager

        raise ValueError(f"Unknown dependency: {name}")


def create_test_application(
    monkeypatch: pytest.MonkeyPatch,
    *,
    health: dict[str, bool] | None = None,
) -> tuple[
    Application,
    FakeLifecycleManager,
    FakeEventPublisher,
]:
    """Create an Application with fake dependencies."""

    publisher = FakeEventPublisher(events=[])
    lifecycle_manager = FakeLifecycleManager(
        health=health,
    )

    container = FakeContainer(
        publisher=publisher,
        lifecycle_manager=lifecycle_manager,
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
    )


def test_application_initial_state(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application starts in CREATED state."""

    app, _, _ = create_test_application(monkeypatch)

    assert app.state == ApplicationState.CREATED


def test_application_start_lifecycle(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application starts providers and reaches RUNNING state."""

    app, lifecycle_manager, publisher = create_test_application(
        monkeypatch,
    )

    app.start()

    assert app.state == ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
        "health_all",
    ]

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

    app, lifecycle_manager, publisher = create_test_application(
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

    app, lifecycle_manager, publisher = create_test_application(
        monkeypatch,
    )

    app.start()
    app.stop()

    assert app.state == ApplicationState.STOPPED

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
        "health_all",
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

    app, lifecycle_manager, publisher = create_test_application(
        monkeypatch,
        health={"Mock": False},
    )

    with pytest.raises(
        RuntimeError,
        match="Provider health check failed",
    ):
        app.start()

    assert app.state != ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
        "health_all",
    ]

    assert publisher.events == []


def test_application_accepts_multiple_healthy_providers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application starts when all providers are healthy."""

    app, lifecycle_manager, publisher = create_test_application(
        monkeypatch,
        health={
            "Mock": True,
            "Secondary": True,
        },
    )

    app.start()

    assert app.state == ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
        "health_all",
    ]

    assert len(publisher.events) == 1


def test_application_rejects_when_any_provider_is_unhealthy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application rejects startup when any provider is unhealthy."""

    app, lifecycle_manager, publisher = create_test_application(
        monkeypatch,
        health={
            "Mock": True,
            "Secondary": False,
        },
    )

    with pytest.raises(
        RuntimeError,
        match="Provider health check failed",
    ):
        app.start()

    assert app.state != ApplicationState.RUNNING

    assert lifecycle_manager.calls == [
        "initialize_all",
        "start_all",
        "health_all",
    ]

    assert publisher.events == []


def test_application_continue_policy_does_not_raise(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Application continues when failure policy is CONTINUE."""

    app, lifecycle_manager, publisher = create_test_application(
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

    app, lifecycle_manager, publisher = create_test_application(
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

    app, lifecycle_manager, publisher = create_test_application(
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

    app, lifecycle_manager, publisher = create_test_application(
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
