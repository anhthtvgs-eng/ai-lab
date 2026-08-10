"""Provider runtime binding contract tests."""

from dataclasses import FrozenInstanceError, fields
from typing import Any

import pytest

from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
    validate_provider_runtime_bindings,
)


def test_runtime_binding_preserves_exact_provider_and_opaque_identity() -> None:
    """Binding holds only the exact provider reference and opaque identity."""

    provider = MockProvider()

    binding = ProviderRuntimeBinding(
        provider=provider,
        runtime_instance_identity="opaque-runtime-A",
    )

    assert binding.provider is provider
    assert binding.runtime_instance_identity == "opaque-runtime-A"
    assert tuple(field.name for field in fields(binding)) == (
        "provider",
        "runtime_instance_identity",
    )


def test_runtime_binding_is_immutable() -> None:
    """Provider reference and runtime identity cannot be replaced."""

    binding = ProviderRuntimeBinding(
        provider=MockProvider(),
        runtime_instance_identity="opaque-runtime-A",
    )

    with pytest.raises(FrozenInstanceError):
        binding.runtime_instance_identity = "opaque-runtime-B"

    with pytest.raises(FrozenInstanceError):
        binding.provider = MockProvider()


@pytest.mark.parametrize(
    "invalid_identity",
    [
        "",
        "   ",
        None,
    ],
)
def test_runtime_binding_rejects_empty_or_invalid_identity(
    invalid_identity: Any,
) -> None:
    """Application runtime identities must be non-empty opaque strings."""

    with pytest.raises(ValueError):
        ProviderRuntimeBinding(
            provider=MockProvider(),
            runtime_instance_identity=invalid_identity,
        )


def test_runtime_binding_validation_rejects_duplicate_identity() -> None:
    """One Application runtime scope cannot publish duplicate identities."""

    candidates = (
        ProviderRuntimeBinding(
            provider=MockProvider(),
            runtime_instance_identity="duplicate-runtime",
        ),
        ProviderRuntimeBinding(
            provider=MockProvider(),
            runtime_instance_identity="duplicate-runtime",
        ),
    )

    with pytest.raises(ValueError):
        validate_provider_runtime_bindings(candidates)
