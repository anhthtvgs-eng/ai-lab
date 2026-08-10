"""Contract tests for canonical provider health observations."""

from datetime import UTC, datetime

import pytest

from ai_lab.core.providers.health import ProviderHealth, ProviderHealthOutcome


def test_health_observation_carries_logical_and_runtime_identity() -> None:
    """A health observation carries both approved identity dimensions."""

    health = ProviderHealth(
        provider_name="provider-a",
        runtime_instance_identity="runtime-A",
        outcome=ProviderHealthOutcome.HEALTHY,
        latency_ms=1.5,
        checked_at=datetime(2026, 8, 10, tzinfo=UTC),
    )

    assert health.provider_name == "provider-a"
    assert health.runtime_instance_identity == "runtime-A"


@pytest.mark.parametrize(
    ("outcome", "expected"),
    [
        (ProviderHealthOutcome.HEALTHY, True),
        (ProviderHealthOutcome.UNHEALTHY, False),
        (ProviderHealthOutcome.UNKNOWN, False),
    ],
)
def test_health_outcomes_have_expected_boolean_projection(
    outcome: ProviderHealthOutcome,
    expected: bool,
) -> None:
    """Only the canonical healthy outcome projects to boolean true."""

    health = ProviderHealth(
        provider_name="provider-a",
        runtime_instance_identity="runtime-A",
        outcome=outcome,
        latency_ms=1.5,
        checked_at=datetime(2026, 8, 10, tzinfo=UTC),
    )

    assert health.healthy is expected


def test_health_observation_preserves_timestamp_latency_and_diagnostic() -> None:
    """Observation metadata and sanitized diagnostic remain available."""

    checked_at = datetime(2026, 8, 10, 12, 30, tzinfo=UTC)

    health = ProviderHealth(
        provider_name="provider-a",
        runtime_instance_identity="runtime-A",
        outcome=ProviderHealthOutcome.UNKNOWN,
        latency_ms=2.75,
        checked_at=checked_at,
        message="Provider health probe failed.",
    )

    assert health.checked_at is checked_at
    assert health.latency_ms == 2.75
    assert health.message == "Provider health probe failed."
