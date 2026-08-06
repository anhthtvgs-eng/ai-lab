"""Application integration tests."""

from ai_lab.core.application.application import Application
from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.events.event_bus import EventBus
from ai_lab.core.providers.manager.provider_lifecycle_manager import (
    ProviderLifecycleManager,
)
from ai_lab.core.providers.mock_provider import MockProvider


def test_application_uses_real_bootstrap_dependencies() -> None:
    """Application should resolve real bootstrap dependencies."""

    app = Application()

    assert isinstance(app.publisher, EventBus)
    assert isinstance(
        app.lifecycle_manager,
        ProviderLifecycleManager,
    )

    provider = app.container.resolve("provider")

    assert isinstance(provider, MockProvider)


def test_application_real_lifecycle_integration() -> None:
    """Application should execute the real provider lifecycle."""

    app = Application()

    assert app.state == ApplicationState.CREATED

    app.start()

    assert app.state == ApplicationState.RUNNING

    provider = app.container.resolve("provider")

    assert provider.state.value == "RUNNING"

    app.stop()

    assert app.state == ApplicationState.STOPPED
    assert provider.state.value == "STOPPED"
