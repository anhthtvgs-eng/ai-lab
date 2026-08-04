"""Tests for ProviderDefinition contract."""

from dataclasses import FrozenInstanceError, fields

import pytest

from ai_lab.core.providers.config.provider_definition import (
    ProviderDefinition,
)


def test_provider_definition_schema() -> None:
    """ProviderDefinition exposes exactly the approved fields."""

    definition_fields = [field.name for field in fields(ProviderDefinition)]

    assert definition_fields == [
        "name",
        "provider_type",
        "implementation_key",
        "model",
        "endpoint",
        "timeout",
        "retry_count",
        "temperature",
        "max_tokens",
        "enabled",
        "capabilities",
    ]


def test_provider_definition_defaults() -> None:
    """ProviderDefinition uses the approved defaults."""

    definition = ProviderDefinition(
        name="Mock",
        provider_type="LLM",
        implementation_key="mock",
        model="mock-model",
        endpoint="http://localhost",
    )

    assert definition.timeout == 60
    assert definition.retry_count == 3
    assert definition.temperature == 0.0
    assert definition.max_tokens == 4096
    assert definition.enabled is True
    assert definition.capabilities == ()


def test_provider_definition_explicit_values() -> None:
    """ProviderDefinition preserves explicitly supplied values."""

    definition = ProviderDefinition(
        name="Example",
        provider_type="LLM",
        implementation_key="example",
        model="example-model",
        endpoint="https://example.invalid",
        timeout=30,
        retry_count=5,
        temperature=0.7,
        max_tokens=8192,
        enabled=False,
        capabilities=("chat", "streaming"),
    )

    assert definition.name == "Example"
    assert definition.provider_type == "LLM"
    assert definition.implementation_key == "example"
    assert definition.model == "example-model"
    assert definition.endpoint == "https://example.invalid"
    assert definition.timeout == 30
    assert definition.retry_count == 5
    assert definition.temperature == 0.7
    assert definition.max_tokens == 8192
    assert definition.enabled is False
    assert definition.capabilities == ("chat", "streaming")


def test_provider_definition_is_frozen() -> None:
    """ProviderDefinition is immutable."""

    definition = ProviderDefinition(
        name="Mock",
        provider_type="LLM",
        implementation_key="mock",
        model="mock-model",
        endpoint="http://localhost",
    )

    with pytest.raises(FrozenInstanceError):
        definition.name = "Changed"  # type: ignore[misc]


def test_provider_definition_is_slots_based() -> None:
    """ProviderDefinition uses slots."""

    assert hasattr(ProviderDefinition, "__slots__")
