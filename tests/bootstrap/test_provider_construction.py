"""Bootstrap provider construction tests."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

import pytest

import ai_lab.core.bootstrap.bootstrap as bootstrap_module
from ai_lab.core.bootstrap.bootstrap import create_container
from ai_lab.core.providers.config.provider_config import ProviderConfig
from ai_lab.core.providers.health import ProviderHealthMonitor, ProviderHealthOutcome
from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
    validate_provider_runtime_bindings,
)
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

    def generate_identity() -> str:
        calls.append(
            (
                "identity",
                "opaque-runtime-A",
            ),
        )
        return "opaque-runtime-A"

    monkeypatch.setattr(
        "ai_lab.core.bootstrap.bootstrap.ProviderRuntimeConfigBuilder.build",
        build,
    )

    monkeypatch.setattr(
        "ai_lab.core.bootstrap.bootstrap.ProviderFactory.create",
        create,
    )

    container = create_container(
        identity_factory=generate_identity,
    )

    assert calls == [
        (
            "build",
            "mock",
        ),
        (
            "create",
            runtime_config,
        ),
        (
            "identity",
            "opaque-runtime-A",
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
    bindings = container.resolve("provider_runtime_bindings")
    assert bindings == (
        ProviderRuntimeBinding(
            provider=provider,
            runtime_instance_identity="opaque-runtime-A",
        ),
    )
    assert bindings[0].provider is provider
    assert (
        container.resolve("provider_manager").get_provider(
            provider.provider_name,
        )
        is provider
    )
    assert container.resolve("provider_lifecycle_manager").providers()[0] is provider
    assert isinstance(
        container.resolve("provider_health_monitor"),
        ProviderHealthMonitor,
    )

    provider.initialize()
    provider.start()
    health = container.resolve("provider_router").health()

    assert health.provider_name == provider.provider_name
    assert health.runtime_instance_identity == "opaque-runtime-A"
    assert health.outcome is ProviderHealthOutcome.HEALTHY


def test_bootstrap_composes_runtime_binding_before_provider_exposure(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Bootstrap validates the complete binding set before publication."""

    calls: list[str] = []
    provider = MockProvider()

    class RecordingProviderManager:
        def register(self, registered_provider: MockProvider) -> None:
            assert registered_provider is provider
            calls.append("provider_manager_registration")

    class RecordingLifecycleManager:
        def register(self, registered_provider: MockProvider) -> None:
            assert registered_provider is provider
            calls.append("lifecycle_manager_registration")

    class RecordingHealthMonitor:
        def __init__(self) -> None:
            calls.append("canonical_health_composition")

    def create_provider(runtime: object) -> MockProvider:
        del runtime
        calls.append("factory_construction")
        return provider

    def generate_identity() -> str:
        calls.append("identity_generation")
        return "opaque-runtime-A"

    def create_binding(
        *,
        provider: MockProvider,
        runtime_instance_identity: str,
    ) -> ProviderRuntimeBinding:
        calls.append("candidate_binding_creation")
        return ProviderRuntimeBinding(
            provider=provider,
            runtime_instance_identity=runtime_instance_identity,
        )

    def validate_candidates(
        candidates: tuple[ProviderRuntimeBinding, ...],
    ) -> tuple[ProviderRuntimeBinding, ...]:
        calls.append("candidate_validation")
        return validate_provider_runtime_bindings(candidates)

    original_register = bootstrap_module.Container.register

    def record_container_registration(
        container: bootstrap_module.Container,
        name: str,
        service: Any,
    ) -> None:
        if name == "provider":
            calls.append("container_provider_exposure")
        elif name == "provider_runtime_bindings":
            calls.append("container_binding_exposure")

        original_register(container, name, service)

    monkeypatch.setattr(
        bootstrap_module.ProviderFactory,
        "create",
        create_provider,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "ProviderRuntimeBinding",
        create_binding,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "validate_provider_runtime_bindings",
        validate_candidates,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "ProviderManager",
        RecordingProviderManager,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "ProviderLifecycleManager",
        RecordingLifecycleManager,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "ProviderHealthMonitor",
        RecordingHealthMonitor,
    )
    monkeypatch.setattr(
        bootstrap_module.Container,
        "register",
        record_container_registration,
    )

    create_container(identity_factory=generate_identity)

    assert calls == [
        "factory_construction",
        "identity_generation",
        "candidate_binding_creation",
        "candidate_validation",
        "provider_manager_registration",
        "lifecycle_manager_registration",
        "container_provider_exposure",
        "container_binding_exposure",
        "canonical_health_composition",
    ]


def test_bootstrap_validation_failure_has_no_provider_runtime_side_effects(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Invalid candidates fail before managers, exposure, or Health composition."""

    side_effects: list[str] = []

    class RecordingProviderManager:
        def register(self, provider: MockProvider) -> None:
            del provider
            side_effects.append("provider_manager_registration")

    class RecordingLifecycleManager:
        def register(self, provider: MockProvider) -> None:
            del provider
            side_effects.append("lifecycle_manager_registration")

    class RecordingHealthMonitor:
        def __init__(self) -> None:
            side_effects.append("canonical_health_composition")

    def reject_candidates(
        candidates: tuple[ProviderRuntimeBinding, ...],
    ) -> tuple[ProviderRuntimeBinding, ...]:
        assert len(candidates) == 1
        raise ValueError("synthetic candidate validation failure")

    original_register = bootstrap_module.Container.register

    def record_container_registration(
        container: bootstrap_module.Container,
        name: str,
        service: Any,
    ) -> None:
        if name in {
            "provider",
            "provider_runtime_bindings",
        }:
            side_effects.append(name)

        original_register(container, name, service)

    monkeypatch.setattr(
        bootstrap_module,
        "validate_provider_runtime_bindings",
        reject_candidates,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "ProviderManager",
        RecordingProviderManager,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "ProviderLifecycleManager",
        RecordingLifecycleManager,
    )
    monkeypatch.setattr(
        bootstrap_module,
        "ProviderHealthMonitor",
        RecordingHealthMonitor,
    )
    monkeypatch.setattr(
        bootstrap_module.Container,
        "register",
        record_container_registration,
    )

    with pytest.raises(
        ValueError,
        match="synthetic candidate validation failure",
    ):
        create_container(
            identity_factory=lambda: "opaque-runtime-A",
        )

    assert side_effects == []


def test_bootstrap_default_identities_are_opaque_non_empty_and_distinct() -> None:
    """Distinct new provider instances receive distinct opaque identities."""

    first_container = create_container()
    second_container = create_container()

    first_binding = first_container.resolve("provider_runtime_bindings")[0]
    second_binding = second_container.resolve("provider_runtime_bindings")[0]

    assert isinstance(first_binding.runtime_instance_identity, str)
    assert first_binding.runtime_instance_identity
    assert isinstance(second_binding.runtime_instance_identity, str)
    assert second_binding.runtime_instance_identity
    assert first_binding.provider is not second_binding.provider
    assert (
        first_binding.runtime_instance_identity
        != second_binding.runtime_instance_identity
    )
