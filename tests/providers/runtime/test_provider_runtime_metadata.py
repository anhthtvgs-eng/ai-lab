"""Provider runtime metadata contract tests."""

from dataclasses import FrozenInstanceError, fields

import pytest

from ai_lab.core.providers.config.provider_config import ProviderConfig
from ai_lab.core.providers.runtime.provider_runtime_metadata import (
    ProviderRuntimeMetadata,
)


def create_provider_config() -> ProviderConfig:
    """Create deterministic provider configuration for tests."""

    return ProviderConfig(
        provider_name="Mock",
        provider_type="LLM",
        model="mock-model",
        endpoint="http://localhost",
        timeout=60,
        retry_count=3,
        temperature=0.0,
        max_tokens=4096,
        enabled=True,
    )


def test_runtime_metadata_schema_contains_only_safe_fields() -> None:
    """Metadata exposes only approved non-secret fields."""

    metadata_fields = [field.name for field in fields(ProviderRuntimeMetadata)]

    assert metadata_fields == [
        "provider_name",
        "provider_type",
        "model",
        "endpoint",
        "timeout",
        "retry_count",
        "temperature",
        "max_tokens",
        "enabled",
    ]

    assert "api_key" not in metadata_fields
    assert "secret" not in metadata_fields
    assert "organization" not in metadata_fields
    assert "project" not in metadata_fields


def test_runtime_metadata_is_created_from_provider_config() -> None:
    """Metadata preserves the approved provider configuration."""

    config = create_provider_config()

    metadata = ProviderRuntimeMetadata.from_config(
        config,
    )

    assert metadata.provider_name == "Mock"
    assert metadata.provider_type == "LLM"
    assert metadata.model == "mock-model"
    assert metadata.endpoint == "http://localhost"
    assert metadata.timeout == 60
    assert metadata.retry_count == 3
    assert metadata.temperature == 0.0
    assert metadata.max_tokens == 4096
    assert metadata.enabled is True


def test_runtime_metadata_is_frozen() -> None:
    """Runtime metadata cannot be modified after construction."""

    metadata = ProviderRuntimeMetadata.from_config(
        create_provider_config(),
    )

    with pytest.raises(FrozenInstanceError):
        metadata.model = "changed"  # type: ignore[misc]


def test_runtime_metadata_uses_slots() -> None:
    """Runtime metadata prevents dynamic attributes."""

    assert hasattr(
        ProviderRuntimeMetadata,
        "__slots__",
    )


def test_runtime_metadata_repr_contains_no_secret_fields() -> None:
    """Metadata representation contains no secret field names."""

    metadata = ProviderRuntimeMetadata.from_config(
        create_provider_config(),
    )

    representation = repr(metadata)

    assert "api_key" not in representation
    assert "secret" not in representation
    assert "organization" not in representation
    assert "project" not in representation
