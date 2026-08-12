"""Contract tests for operation-scoped provider runtime access."""

from collections.abc import Callable
from dataclasses import FrozenInstanceError

import pytest

from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.runtime.provider_runtime_access import (
    ProviderRuntimeAccess,
    create_provider_runtime_acquirer,
)
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
)
from ai_lab.core.providers.state.provider_state import ProviderState


def _running_provider() -> MockProvider:
    provider = MockProvider()
    provider.initialize()
    provider.start()
    return provider


def test_acquisition_preserves_identity_and_restricts_runtime_access() -> None:
    provider = _running_provider()
    binding = ProviderRuntimeBinding(provider, "runtime-A")
    acquire = create_provider_runtime_acquirer(
        binding,
        is_eligible=lambda: True,
    )

    first = acquire()
    second = acquire()

    assert isinstance(first, ProviderRuntimeAccess)
    assert first.logical_provider_identity == "Mock"
    assert first.runtime_instance_identity == "runtime-A"
    assert second.logical_provider_identity == "Mock"
    assert second.runtime_instance_identity == "runtime-A"
    assert first.execute("bridge") == "Mock Provider Response\nPrompt: bridge"
    assert not hasattr(first, "provider")
    assert not hasattr(first, "initialize")
    assert not hasattr(first, "start")
    assert not hasattr(first, "stop")
    assert not hasattr(first, "shutdown")
    assert not hasattr(first, "release")


def test_runtime_access_correlation_pair_is_immutable() -> None:
    access = ProviderRuntimeAccess(
        "provider-a",
        "runtime-A",
        lambda prompt, **kwargs: prompt,
    )

    with pytest.raises(FrozenInstanceError):
        access.logical_provider_identity = "provider-b"  # type: ignore[misc]

    with pytest.raises(FrozenInstanceError):
        access.runtime_instance_identity = "runtime-B"  # type: ignore[misc]

    with pytest.raises(TypeError):
        access.acquisition_metadata["logical_provider_identity"] = (  # type: ignore[index]
            "provider-b"
        )


@pytest.mark.parametrize("identity", ["", "   ", None])
def test_runtime_access_rejects_invalid_logical_identity(identity: object) -> None:
    with pytest.raises(ValueError):
        ProviderRuntimeAccess(
            logical_provider_identity=identity,  # type: ignore[arg-type]
            runtime_instance_identity="runtime-A",
            execute_operation=lambda prompt, **kwargs: prompt,
        )


@pytest.mark.parametrize("identity", ["", "   ", None])
def test_runtime_access_rejects_invalid_identity(identity: object) -> None:
    with pytest.raises(ValueError):
        ProviderRuntimeAccess(
            logical_provider_identity="provider-a",
            runtime_instance_identity=identity,  # type: ignore[arg-type]
            execute_operation=lambda prompt, **kwargs: prompt,
        )


def test_acquisition_fails_closed_when_runtime_is_not_eligible() -> None:
    provider = MockProvider()
    binding = ProviderRuntimeBinding(provider, "runtime-A")
    acquire = create_provider_runtime_acquirer(
        binding,
        is_eligible=lambda: False,
    )

    with pytest.raises(RuntimeError, match="No eligible provider runtime"):
        acquire()


@pytest.mark.parametrize(
    "prepare",
    [
        lambda provider: None,
        lambda provider: provider.initialize(),
        lambda provider: (
            provider.initialize(),
            provider.start(),
            provider.stop(),
            provider.shutdown(),
        ),
    ],
    ids=["created", "ready-not-started", "terminal"],
)
def test_owner_attestation_rejects_ineligible_lifecycle_states(
    prepare: Callable[[MockProvider], object],
) -> None:
    provider = MockProvider()
    prepare(provider)
    binding = ProviderRuntimeBinding(provider, "runtime-A")
    acquire = create_provider_runtime_acquirer(
        binding,
        is_eligible=lambda: provider.state is ProviderState.RUNNING,
    )

    with pytest.raises(RuntimeError, match="No eligible provider runtime"):
        acquire()


def test_distinct_runtimes_preserve_distinct_identities() -> None:
    first = _running_provider()
    second = _running_provider()
    first_access = create_provider_runtime_acquirer(
        ProviderRuntimeBinding(first, "runtime-A"),
        is_eligible=lambda: True,
    )()
    second_access = create_provider_runtime_acquirer(
        ProviderRuntimeBinding(second, "runtime-B"),
        is_eligible=lambda: True,
    )()

    assert first_access.logical_provider_identity == "Mock"
    assert first_access.runtime_instance_identity == "runtime-A"
    assert second_access.logical_provider_identity == "Mock"
    assert second_access.runtime_instance_identity == "runtime-B"


def test_acquisition_failure_is_sanitized() -> None:
    provider = _running_provider()
    binding = ProviderRuntimeBinding(provider, "runtime-A")

    def failing_eligibility() -> bool:
        raise RuntimeError("synthetic-secret-marker")

    acquire = create_provider_runtime_acquirer(
        binding,
        is_eligible=failing_eligibility,
    )

    with pytest.raises(RuntimeError) as captured:
        acquire()

    assert "synthetic-secret-marker" not in str(captured.value)


def test_acquisition_metadata_does_not_receive_execution_payload() -> None:
    provider = _running_provider()
    binding = ProviderRuntimeBinding(provider, "runtime-A")
    eligibility_calls: list[tuple[object, ...]] = []

    def is_eligible() -> bool:
        eligibility_calls.append(())
        return True

    acquire: Callable[[], ProviderRuntimeAccess] = create_provider_runtime_acquirer(
        binding,
        is_eligible=is_eligible,
    )

    access = acquire()
    result = access.execute("synthetic-request-marker")

    assert result.endswith("synthetic-request-marker")
    assert eligibility_calls == [()]
    assert dict(access.acquisition_metadata) == {
        "logical_provider_identity": "Mock",
        "runtime_instance_identity": "runtime-A",
    }
