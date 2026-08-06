"""Provider runtime configuration builder tests."""

import pytest

from ai_lab.core.providers.config.provider_config import ProviderConfig
from ai_lab.core.providers.runtime.provider_runtime_config import (
    ProviderRuntimeConfig,
)
from ai_lab.core.providers.runtime.provider_runtime_config_builder import (
    ProviderRuntimeConfigBuilder,
)
from ai_lab.core.providers.secrets.provider_secret import ProviderSecret


def test_build_mock_runtime_config() -> None:
    """Builder creates a complete Mock Provider runtime configuration."""

    runtime = ProviderRuntimeConfigBuilder.build("mock")

    assert isinstance(runtime, ProviderRuntimeConfig)
    assert isinstance(runtime.config, ProviderConfig)
    assert isinstance(runtime.secret, ProviderSecret)

    assert runtime.config.provider_name == "Mock"
    assert runtime.config.provider_type == "LLM"
    assert runtime.config.model == "mock-model"
    assert runtime.config.endpoint == "http://localhost"

    assert runtime.config.timeout == 60
    assert runtime.config.retry_count == 3
    assert runtime.config.temperature == 0.0
    assert runtime.config.max_tokens == 4096
    assert runtime.config.enabled is True

    assert runtime.secret.api_key


def test_build_is_case_insensitive() -> None:
    """Builder resolves provider names without case sensitivity."""

    lower = ProviderRuntimeConfigBuilder.build("mock")
    upper = ProviderRuntimeConfigBuilder.build("MOCK")

    assert lower.config.provider_name == "Mock"
    assert upper.config.provider_name == "Mock"


def test_build_unknown_provider_raises_value_error() -> None:
    """Builder rejects unknown providers."""

    with pytest.raises(
        ValueError,
        match="Unknown provider: missing",
    ):
        ProviderRuntimeConfigBuilder.build("missing")


def test_runtime_config_uses_slots() -> None:
    """Runtime configuration uses slots."""

    assert hasattr(ProviderRuntimeConfig, "__slots__")
