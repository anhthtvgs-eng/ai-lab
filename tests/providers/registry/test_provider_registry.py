from __future__ import annotations

import pytest

from ai_lab.core.providers.base_provider import BaseProvider
from ai_lab.core.providers.registry.provider_registry import ProviderRegistry


class ProviderA(BaseProvider):
    """Test provider A."""

    @property
    def provider_name(self) -> str:
        return "provider-a"

    @property
    def provider_type(self) -> str:
        return "LLM"

    def initialize(self) -> None:
        pass

    def shutdown(self) -> None:
        pass

    def health_check(self) -> bool:
        return True

    def generate(
        self,
        prompt: str,
        **kwargs: object,
    ) -> str:
        return f"A:{prompt}"


class ProviderB(BaseProvider):
    """Test provider B."""

    @property
    def provider_name(self) -> str:
        return "provider-b"

    @property
    def provider_type(self) -> str:
        return "LLM"

    def initialize(self) -> None:
        pass

    def shutdown(self) -> None:
        pass

    def health_check(self) -> bool:
        return True

    def generate(
        self,
        prompt: str,
        **kwargs: object,
    ) -> str:
        return f"B:{prompt}"


def test_register_and_get_provider() -> None:
    registry = ProviderRegistry()

    registry.register(
        "provider-a",
        ProviderA,
    )

    assert registry.get("provider-a") is ProviderA


def test_registry_is_case_insensitive() -> None:
    registry = ProviderRegistry()

    registry.register(
        "Mock",
        ProviderA,
    )

    assert registry.exists("mock") is True
    assert registry.exists("MOCK") is True
    assert registry.get("mock") is ProviderA
    assert registry.get("MOCK") is ProviderA


def test_get_unknown_provider_raises_value_error() -> None:
    registry = ProviderRegistry()

    with pytest.raises(
        ValueError,
        match="Provider 'missing' is not registered\\.",
    ):
        registry.get("missing")


def test_exists_returns_false_for_unknown_provider() -> None:
    registry = ProviderRegistry()

    assert registry.exists("missing") is False


def test_providers_returns_registered_provider_names() -> None:
    registry = ProviderRegistry()

    registry.register(
        "provider-a",
        ProviderA,
    )
    registry.register(
        "provider-b",
        ProviderB,
    )

    assert registry.providers() == [
        "provider-a",
        "provider-b",
    ]


def test_duplicate_registration_overwrites_existing_provider() -> None:
    registry = ProviderRegistry()

    registry.register(
        "mock",
        ProviderA,
    )
    registry.register(
        "MOCK",
        ProviderB,
    )

    assert registry.get("mock") is ProviderB
    assert registry.get("MOCK") is ProviderB
    assert registry.providers() == ["mock"]
