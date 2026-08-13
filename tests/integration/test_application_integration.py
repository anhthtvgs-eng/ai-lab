"""Application integration tests."""

from typing import Any

from ai_lab.core.application.application import Application
from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.events.event_bus import EventBus
from ai_lab.core.providers.health import ProviderHealth
from ai_lab.core.providers.manager.provider_lifecycle_manager import (
    ProviderLifecycleManager,
)
from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.router.provider_router import ProviderRouter


def test_application_uses_real_bootstrap_dependencies() -> None:
    """Application should resolve real bootstrap dependencies."""

    app = Application()

    assert isinstance(app.publisher, EventBus)
    assert isinstance(
        app.lifecycle_manager,
        ProviderLifecycleManager,
    )

    provider = app.container.resolve("provider")
    binding = app.container.resolve("provider_runtime_bindings")[0]

    assert isinstance(provider, MockProvider)
    assert binding.provider is provider
    assert binding.runtime_instance_identity
    assert app.container.resolve("provider_manager").get_provider("Mock") is provider
    assert app.lifecycle_manager.providers()[0] is provider


def test_application_real_lifecycle_integration() -> None:
    """Application should execute the real provider lifecycle."""

    app = Application()
    binding = app.runtime_bindings[0]
    observations: list[tuple[Any, str, ProviderHealth]] = []
    check = app.health_monitor.check

    def record_check(
        provider: Any,
        *,
        runtime_instance_identity: str | None = None,
    ) -> ProviderHealth:
        assert runtime_instance_identity is not None
        observation = check(
            provider,
            runtime_instance_identity=runtime_instance_identity,
        )
        observations.append(
            (
                provider,
                runtime_instance_identity,
                observation,
            ),
        )
        return observation

    app.health_monitor.check = record_check  # type: ignore[method-assign]

    assert app.state == ApplicationState.CREATED

    app.start()

    assert app.state == ApplicationState.RUNNING

    assert len(observations) == 1
    observed_provider, observed_identity, observation = observations[0]
    assert observed_provider is binding.provider
    assert observed_identity == binding.runtime_instance_identity
    assert observation.runtime_instance_identity == binding.runtime_instance_identity
    assert observation.provider_name == binding.provider.provider_name

    provider = app.container.resolve("provider")

    assert provider.state.value == "RUNNING"

    app.stop()

    assert app.state == ApplicationState.STOPPED
    assert provider.state.value == "STOPPED"


def test_application_owns_runtime_borrowed_by_router() -> None:
    """Router borrows the bound runtime only while the owner keeps it eligible."""

    app = Application()
    binding = app.runtime_bindings[0]

    assert isinstance(app.router, ProviderRouter)
    assert app.container.resolve("provider_router") is app.router

    try:
        app.router.route("before-start")
    except RuntimeError as exc:
        assert str(exc) == "Provider runtime acquisition failed."
    else:
        raise AssertionError("Unstarted runtime must not be acquired")

    try:
        app.router.health()
    except RuntimeError as exc:
        assert str(exc) == "Provider Health acquisition failed."
    else:
        raise AssertionError("Unstarted runtime must not be observed")

    app.start()

    result = app.router.route("bridge")
    health = app.router.health()

    assert result == "Mock Provider Response\nPrompt: bridge"
    assert result is not binding.provider
    assert health.provider_name == binding.provider.provider_name
    assert health.runtime_instance_identity == binding.runtime_instance_identity

    app.stop()

    try:
        app.router.route("after-stop")
    except RuntimeError as exc:
        assert str(exc) == "Provider runtime acquisition failed."
    else:
        raise AssertionError("Terminal runtime must not be acquired")

    try:
        app.router.health()
    except RuntimeError as exc:
        assert str(exc) == "Provider Health acquisition failed."
    else:
        raise AssertionError("Terminal runtime must not be observed")


def test_application_route_records_canonical_runtime_metrics() -> None:
    """Real composition records repeated routes against the bound identity pair."""

    app = Application()
    binding = app.runtime_bindings[0]

    app.start()

    try:
        app.router.route("first")
        app.router.route("second")

        metrics = app.router.metrics.metrics(
            binding.provider.provider_name,
            runtime_instance_identity=binding.runtime_instance_identity,
        )

        assert metrics.total_requests == 2
        assert metrics.successful_requests == 2
        assert metrics.failed_requests == 0
        assert metrics.total_tokens is None
    finally:
        app.stop()

    assert app.state == ApplicationState.STOPPED
