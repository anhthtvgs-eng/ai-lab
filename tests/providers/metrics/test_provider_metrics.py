"""Contract tests for provider request/performance metrics."""

from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics


def test_metrics_carries_logical_and_runtime_identity() -> None:
    """Metrics carry both semantic correlation dimensions."""

    metrics = ProviderMetrics.create(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )

    assert metrics.provider_name == "provider-a"
    assert metrics.runtime_instance_identity == "runtime-A"


def test_metrics_records_success_failure_latency_and_tokens() -> None:
    """Existing accumulated request measurements remain intact."""

    metrics = ProviderMetrics.create(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )

    metrics.record_success(latency_ms=100, tokens=25)
    metrics.record_failure(latency_ms=300)

    assert metrics.total_requests == 2
    assert metrics.successful_requests == 1
    assert metrics.failed_requests == 1
    assert metrics.total_latency_ms == 400
    assert metrics.average_latency_ms == 200
    assert metrics.total_tokens == 25
    assert metrics.success_rate == 0.5
    assert metrics.error_rate == 0.5


def test_metrics_does_not_contain_health_outcome() -> None:
    """Request metrics do not absorb canonical Health state."""

    metrics = ProviderMetrics.create(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )

    assert not hasattr(metrics, "outcome")
    assert not hasattr(metrics, "healthy")
    assert not hasattr(metrics, "health_check_latency_ms")


def test_token_usage_is_initially_unavailable() -> None:
    metrics = ProviderMetrics.create("provider-a")

    assert metrics.total_tokens is None


def test_measured_zero_is_distinct_from_unavailable() -> None:
    metrics = ProviderMetrics.create("provider-a")

    metrics.record_success(latency_ms=10, tokens=0)

    assert metrics.total_tokens == 0


def test_positive_token_measurements_accumulate() -> None:
    metrics = ProviderMetrics.create("provider-a")

    metrics.record_success(latency_ms=10, tokens=10)
    metrics.record_success(latency_ms=20, tokens=15)

    assert metrics.total_tokens == 25


def test_unavailable_token_sample_preserves_measured_aggregate() -> None:
    metrics = ProviderMetrics.create("provider-a")

    metrics.record_success(latency_ms=10, tokens=10)
    metrics.record_success(latency_ms=20)

    assert metrics.total_tokens == 10
