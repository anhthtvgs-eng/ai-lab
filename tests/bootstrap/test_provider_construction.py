"""Bootstrap provider construction tests."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

from ai_lab.core.bootstrap.bootstrap import create_container
from ai_lab.core.providers.config.provider_config import ProviderConfig
from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.runtime.provider_runtime_metadata import (
    ProviderRuntimeMetadata,
)


def test_bootstrap_uses_runtime_builder_and_factory(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Bootstrap constructs and registers the provider runtime contracts."""

    calls: list[tuple[str, Any]] = []

    config = ProviderConfig(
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

    runtime_config = SimpleNamespace(
        config=config,
        secret=object(),
    )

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

    metadata = container.resolve(
        "provider_runtime_metadata",
    )

    assert metadata == ProviderRuntimeMetadata.from_config(
        config,
    )
    assert metadata is not runtime_config
    assert not hasattr(
        metadata,
        "secret",
    )
    assert not hasattr(
        metadata,
        "api_key",
    )

    assert container.resolve("provider") is provider
    assert (
        container.resolve("provider_manager").get_provider(
            provider.provider_name,
        )
        is provider
    )
    assert container.resolve("provider_lifecycle_manager").providers()[0] is provider
