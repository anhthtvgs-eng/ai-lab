"""Contract tests for runtime-scoped provider metrics collection."""

from ai_lab.core.providers.telemetry.provider_metrics_collector import (
    ProviderMetricsCollector,
)


def test_collector_records_and_retrieves_runtime_scoped_metrics() -> None:
    """Recording and retrieval preserve the supplied correlation pair."""

    collector = ProviderMetricsCollector()

    collector.record_success(
        "provider-a",
        latency_ms=100,
        tokens=25,
        runtime_instance_identity="runtime-A",
    )

    metrics = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )

    assert metrics.provider_name == "provider-a"
    assert metrics.runtime_instance_identity == "runtime-A"
    assert metrics.total_requests == 1


def test_collector_keeps_same_name_runtime_instances_separate() -> None:
    """Same-name concrete runtime instances never share one record."""

    collector = ProviderMetricsCollector()

    runtime_a = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )
    runtime_b = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-B",
    )

    assert runtime_a is not runtime_b
    assert runtime_a.runtime_instance_identity == "runtime-A"
    assert runtime_b.runtime_instance_identity == "runtime-B"


def test_collector_aggregates_each_runtime_instance_independently() -> None:
    """Measurements update only the matching runtime-scoped aggregate."""

    collector = ProviderMetricsCollector()

    collector.record_success(
        "provider-a",
        latency_ms=100,
        tokens=25,
        runtime_instance_identity="runtime-A",
    )
    collector.record_failure(
        "provider-a",
        latency_ms=300,
        runtime_instance_identity="runtime-B",
    )

    runtime_a = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )
    runtime_b = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-B",
    )

    assert runtime_a.successful_requests == 1
    assert runtime_a.failed_requests == 0
    assert runtime_a.total_latency_ms == 100
    assert runtime_b.successful_requests == 0
    assert runtime_b.failed_requests == 1
    assert runtime_b.total_latency_ms == 300


def test_collector_reset_clears_runtime_scoped_metrics() -> None:
    """Reset removes canonical and compatibility records alike."""

    collector = ProviderMetricsCollector()
    original = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )
    original.record_success(latency_ms=100, tokens=25)

    collector.reset()

    recreated = collector.metrics(
        "provider-a",
        runtime_instance_identity="runtime-A",
    )

    assert recreated is not original
    assert recreated.total_requests == 0


def test_name_only_metrics_remains_available_for_single_instance_compatibility() -> (
    None
):
    """The existing name-only API and summary remain compatible."""

    collector = ProviderMetricsCollector()

    collector.record_success(
        "provider-a",
        latency_ms=100,
        tokens=25,
    )

    metrics = collector.metrics("provider-a")
    summary = collector.summary()

    assert metrics.runtime_instance_identity is None
    assert summary == {"provider-a": metrics}


def test_collector_success_can_omit_token_measurement() -> None:
    collector = ProviderMetricsCollector()

    collector.record_success("provider-a", latency_ms=10)

    assert collector.metrics("provider-a").total_tokens is None


def test_collector_preserves_genuinely_measured_zero() -> None:
    collector = ProviderMetricsCollector()

    collector.record_success("provider-a", latency_ms=10, tokens=0)

    assert collector.metrics("provider-a").total_tokens == 0


def test_collector_preserves_positive_measured_tokens() -> None:
    collector = ProviderMetricsCollector()

    collector.record_success("provider-a", latency_ms=10, tokens=25)

    assert collector.metrics("provider-a").total_tokens == 25
