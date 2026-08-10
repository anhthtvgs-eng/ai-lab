"""Contract tests for provider health observation orchestration."""

from datetime import UTC, datetime

from ai_lab.core.providers.health import (
    ProviderHealthMonitor,
    ProviderHealthOutcome,
)


class FakeProvider:
    """Deterministic provider probe for monitor tests."""

    def __init__(self, result: bool = True) -> None:
        self.result = result
        self.calls = 0

    @property
    def provider_name(self) -> str:
        """Return logical provider identity."""

        return "provider-a"

    def health_check(self) -> bool:
        """Return the configured probe result."""

        self.calls += 1
        return self.result


class FailingProvider(FakeProvider):
    """Provider whose probe contains synthetic sensitive content."""

    def health_check(self) -> bool:
        """Raise one deterministic probe failure."""

        self.calls += 1
        raise RuntimeError("synthetic-secret-marker")


def test_monitor_invokes_probe_once_and_returns_healthy_observation() -> None:
    """One positive probe produces one healthy observation."""

    provider = FakeProvider()

    health = ProviderHealthMonitor().check(
        provider,  # type: ignore[arg-type]
        runtime_instance_identity="runtime-A",
    )

    assert provider.calls == 1
    assert health.outcome is ProviderHealthOutcome.HEALTHY


def test_monitor_normalizes_false_probe_to_unhealthy() -> None:
    """A completed negative probe is canonically unhealthy."""

    health = ProviderHealthMonitor().check(
        FakeProvider(result=False),  # type: ignore[arg-type]
        runtime_instance_identity="runtime-A",
    )

    assert health.outcome is ProviderHealthOutcome.UNHEALTHY
    assert health.healthy is False


def test_monitor_normalizes_probe_exception_to_unknown() -> None:
    """A failed probe produces UNKNOWN instead of propagating the failure."""

    provider = FailingProvider()

    health = ProviderHealthMonitor().check(
        provider,  # type: ignore[arg-type]
        runtime_instance_identity="runtime-A",
    )

    assert provider.calls == 1
    assert health.outcome is ProviderHealthOutcome.UNKNOWN
    assert health.healthy is False


def test_monitor_propagates_runtime_instance_identity() -> None:
    """The monitor carries an already-bound identity without replacing it."""

    health = ProviderHealthMonitor().check(
        FakeProvider(),  # type: ignore[arg-type]
        runtime_instance_identity="runtime-B",
    )

    assert health.provider_name == "provider-a"
    assert health.runtime_instance_identity == "runtime-B"


def test_monitor_records_probe_latency_and_observation_time() -> None:
    """The monitor owns probe timing and observation timestamping."""

    before = datetime.now(UTC)
    health = ProviderHealthMonitor().check(
        FakeProvider(),  # type: ignore[arg-type]
        runtime_instance_identity="runtime-A",
    )
    after = datetime.now(UTC)

    assert health.latency_ms >= 0
    assert before <= health.checked_at <= after


def test_monitor_does_not_expose_raw_exception_secret() -> None:
    """Probe exception content does not enter the canonical diagnostic."""

    health = ProviderHealthMonitor().check(
        FailingProvider(),  # type: ignore[arg-type]
        runtime_instance_identity="runtime-A",
    )

    assert health.message == "Provider health probe failed."
    assert "synthetic-secret-marker" not in health.message
