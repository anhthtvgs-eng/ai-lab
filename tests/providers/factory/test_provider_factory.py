"""Provider factory tests."""

import pytest

from ai_lab.core.providers.factory.provider_factory import ProviderFactory
from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.runtime.provider_runtime_config_builder import (
    ProviderRuntimeConfigBuilder,
)
from ai_lab.core.providers.state.provider_state import ProviderState


def test_factory_creates_mock_provider() -> None:
    """Factory creates a MockProvider from runtime configuration."""

    runtime = ProviderRuntimeConfigBuilder.build("mock")

    provider = ProviderFactory.create(runtime)

    assert isinstance(provider, MockProvider)
    assert provider.provider_name == "Mock"
    assert provider.provider_type == "LLM"
    assert provider.state == ProviderState.CREATED


def test_factory_provider_supports_complete_lifecycle() -> None:
    """Factory-created provider supports the lifecycle contract."""

    runtime = ProviderRuntimeConfigBuilder.build("mock")

    provider = ProviderFactory.create(runtime)

    provider.initialize()

    assert provider.state == ProviderState.READY

    provider.start()

    assert provider.state == ProviderState.RUNNING
    assert provider.health_check() is True

    provider.stop()

    assert provider.state == ProviderState.STOPPED

    provider.shutdown()

    assert provider.state == ProviderState.STOPPED


def test_factory_created_provider_rejects_restart_after_shutdown() -> None:
    """Factory-created provider cannot restart after shutdown."""

    runtime = ProviderRuntimeConfigBuilder.build("mock")

    provider = ProviderFactory.create(runtime)

    provider.initialize()
    provider.start()
    provider.stop()
    provider.shutdown()

    assert provider.state == ProviderState.STOPPED

    with pytest.raises(RuntimeError):
        provider.initialize()

    assert provider.state == ProviderState.STOPPED
    assert provider.health_check() is False

    with pytest.raises(RuntimeError):
        provider.start()

    assert provider.state == ProviderState.STOPPED
    assert provider.health_check() is False


def test_factory_rejects_unknown_runtime_provider() -> None:
    """Factory rejects unsupported provider implementations."""

    runtime = ProviderRuntimeConfigBuilder.build("mock")
    runtime.config.provider_name = "Missing"

    with pytest.raises(
        ValueError,
        match="Unknown provider: missing",
    ):
        ProviderFactory.create(runtime)
