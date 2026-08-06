"""Bootstrap provider construction tests."""

from __future__ import annotations

from typing import Any

import pytest

from ai_lab.core.bootstrap.bootstrap import create_container
from ai_lab.core.providers.mock_provider import MockProvider


def test_bootstrap_uses_runtime_builder_and_factory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Bootstrap constructs the provider through builder and factory."""

    calls: list[tuple[str, Any]] = []
    runtime_config = object()
    provider = MockProvider()

    def build(provider_name: str) -> object:
        calls.append(
            (
                "build",
                provider_name,
            ),
        )
        return runtime_config

    def create(runtime: object) -> MockProvider:
        calls.append(
            (
                "create",
                runtime,
            ),
        )
        return provider

    monkeypatch.setattr(
        "ai_lab.core.bootstrap.bootstrap.ProviderRuntimeConfigBuilder.build",
        build,
    )

    monkeypatch.setattr(
        "ai_lab.core.bootstrap.bootstrap.ProviderFactory.create",
        create,
    )

    container = create_container()

    assert calls == [
        (
            "build",
            "mock",
        ),
        (
            "create",
            runtime_config,
        ),
    ]

    assert container.resolve("provider") is provider
    assert (
        container.resolve("provider_manager").get_provider(
            provider.provider_name,
        )
        is provider
    )
    assert container.resolve("provider_lifecycle_manager").providers()[0] is provider
