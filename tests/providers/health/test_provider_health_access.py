"""D-019 restricted canonical Health observation access tests."""

from dataclasses import FrozenInstanceError

import pytest

from ai_lab.core.providers.health.provider_health import (
    ProviderHealth,
    ProviderHealthOutcome,
)
from ai_lab.core.providers.health.provider_health_access import (
    ProviderHealthAccess,
    create_provider_health_acquirer,
)
from ai_lab.core.providers.health.provider_health_monitor import (
    ProviderHealthMonitor,
)
from ai_lab.core.providers.mock_provider import MockProvider
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
)
from ai_lab.core.providers.state.provider_state import ProviderState


def _observation(runtime_identity: str = "runtime-A") -> ProviderHealth:
    return ProviderHealth.create(
        "Mock",
        ProviderHealthOutcome.HEALTHY,
        1.0,
        runtime_instance_identity=runtime_identity,
    )


def test_access_is_immutable_and_exposes_only_health_capability() -> None:
    """Access carries identities and observation without broader authority."""

    access = ProviderHealthAccess("Mock", "runtime-A", _observation)

    assert access.observe().runtime_instance_identity == "runtime-A"

    with pytest.raises(FrozenInstanceError):
        access.logical_provider_identity = "Other"  # type: ignore[misc]

    with pytest.raises(FrozenInstanceError):
        access.runtime_instance_identity = "runtime-B"  # type: ignore[misc]

    for forbidden in (
        "execute",
        "initialize",
        "start",
        "stop",
        "shutdown",
        "release",
        "dispose",
        "provider",
        "binding",
        "application",
        "container",
    ):
        assert not hasattr(access, forbidden)


@pytest.mark.parametrize("identity", [None, 1, "", "   "])
@pytest.mark.parametrize(
    "field",
    ["logical_provider_identity", "runtime_instance_identity"],
)
def test_access_rejects_invalid_identity(field: str, identity: object) -> None:
    """Both correlation identities must be non-empty strings."""

    values = {
        "logical_provider_identity": "Mock",
        "runtime_instance_identity": "runtime-A",
    }
    values[field] = identity

    with pytest.raises(ValueError):
        ProviderHealthAccess(
            values["logical_provider_identity"],  # type: ignore[arg-type]
            values["runtime_instance_identity"],  # type: ignore[arg-type]
            _observation,
        )


def test_access_rejects_non_callable_observation() -> None:
    with pytest.raises(TypeError):
        ProviderHealthAccess("Mock", "runtime-A", object())  # type: ignore[arg-type]


def test_owner_backed_acquirer_observes_exact_binding_once() -> None:
    """The owner closure probes exactly the bound runtime and preserves its pair."""

    provider = MockProvider()
    provider.initialize()
    provider.start()
    binding = ProviderRuntimeBinding(provider, "runtime-A")
    calls = 0

    class RecordingMonitor(ProviderHealthMonitor):
        def check(self, observed_provider, *, runtime_instance_identity=None):
            nonlocal calls
            calls += 1
            assert observed_provider is provider
            return super().check(
                observed_provider,
                runtime_instance_identity=runtime_instance_identity,
            )

    acquire = create_provider_health_acquirer(
        binding,
        RecordingMonitor(),
        is_eligible=lambda: provider.state is ProviderState.RUNNING,
    )

    access = acquire()
    result = access.observe()

    assert calls == 1
    assert access.logical_provider_identity == "Mock"
    assert access.runtime_instance_identity == "runtime-A"
    assert result.provider_name == "Mock"
    assert result.runtime_instance_identity == "runtime-A"


def test_owner_backed_acquirer_enforces_lifecycle_eligibility() -> None:
    provider = MockProvider()
    acquire = create_provider_health_acquirer(
        ProviderRuntimeBinding(provider, "runtime-A"),
        ProviderHealthMonitor(),
        is_eligible=lambda: provider.state is ProviderState.RUNNING,
    )

    with pytest.raises(RuntimeError, match="No eligible provider Health access"):
        acquire()

    provider.initialize()
    provider.start()
    assert acquire().observe().outcome is ProviderHealthOutcome.HEALTHY

    provider.stop()
    with pytest.raises(RuntimeError, match="No eligible provider Health access"):
        acquire()


def test_owner_backed_acquirer_sanitizes_eligibility_failure() -> None:
    provider = MockProvider()

    def fail_eligibility() -> bool:
        raise RuntimeError("synthetic-secret-marker")

    acquire = create_provider_health_acquirer(
        ProviderRuntimeBinding(provider, "runtime-A"),
        ProviderHealthMonitor(),
        is_eligible=fail_eligibility,
    )

    with pytest.raises(RuntimeError) as error:
        acquire()

    assert str(error.value) == "Provider Health acquisition failed."
    assert error.value.__cause__ is None


def test_same_logical_identity_distinct_runtimes_remain_distinguishable() -> None:
    first = MockProvider()
    second = MockProvider()
    first.initialize()
    first.start()
    second.initialize()
    second.start()

    first_access = create_provider_health_acquirer(
        ProviderRuntimeBinding(first, "runtime-A"),
        ProviderHealthMonitor(),
        is_eligible=lambda: True,
    )()
    second_access = create_provider_health_acquirer(
        ProviderRuntimeBinding(second, "runtime-B"),
        ProviderHealthMonitor(),
        is_eligible=lambda: True,
    )()

    assert first_access.logical_provider_identity == "Mock"
    assert second_access.logical_provider_identity == "Mock"
    assert first_access.observe().runtime_instance_identity == "runtime-A"
    assert second_access.observe().runtime_instance_identity == "runtime-B"


def test_sequential_observations_preserve_exact_identity_pair() -> None:
    provider = MockProvider()
    provider.initialize()
    provider.start()
    access = create_provider_health_acquirer(
        ProviderRuntimeBinding(provider, "runtime-A"),
        ProviderHealthMonitor(),
        is_eligible=lambda: True,
    )()

    first = access.observe()
    second = access.observe()

    assert (first.provider_name, first.runtime_instance_identity) == (
        "Mock",
        "runtime-A",
    )
    assert (second.provider_name, second.runtime_instance_identity) == (
        "Mock",
        "runtime-A",
    )
    assert first is not second


def test_probe_exception_returns_sanitized_unknown() -> None:
    provider = MockProvider()
    provider.initialize()
    provider.start()

    def fail_probe() -> bool:
        raise RuntimeError("synthetic-secret-marker")

    provider.health_check = fail_probe  # type: ignore[method-assign]
    access = create_provider_health_acquirer(
        ProviderRuntimeBinding(provider, "runtime-A"),
        ProviderHealthMonitor(),
        is_eligible=lambda: True,
    )()

    observation = access.observe()

    assert observation.outcome is ProviderHealthOutcome.UNKNOWN
    assert observation.message == "Provider health probe failed."
    assert "synthetic-secret-marker" not in observation.message
