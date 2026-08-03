"""Enterprise provider performance analyzer."""

from __future__ import annotations

from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics


class ProviderPerformanceAnalyzer:
    """Analyze provider performance."""

    @staticmethod
    def success_rate(
        metrics: ProviderMetrics,
    ) -> float:
        """Return success rate."""

        return metrics.success_rate

    @staticmethod
    def error_rate(
        metrics: ProviderMetrics,
    ) -> float:
        """Return error rate."""

        return metrics.error_rate

    @staticmethod
    def average_latency(
        metrics: ProviderMetrics,
    ) -> float:
        """Return average latency."""

        return metrics.average_latency_ms

    @staticmethod
    def performance_score(
        metrics: ProviderMetrics,
    ) -> float:
        """Calculate provider score."""

        if metrics.total_requests == 0:
            return 0.0

        latency_score = max(
            0.0,
            1000.0 - metrics.average_latency_ms,
        )

        reliability_score = metrics.success_rate * 1000.0

        return latency_score + reliability_score

    @staticmethod
    def compare(
        left: ProviderMetrics,
        right: ProviderMetrics,
    ) -> int:
        """Compare two providers."""

        left_score = ProviderPerformanceAnalyzer.performance_score(
            left,
        )

        right_score = ProviderPerformanceAnalyzer.performance_score(
            right,
        )

        if left_score > right_score:
            return 1

        if left_score < right_score:
            return -1

        return 0

    @staticmethod
    def rank(
        providers: list[ProviderMetrics,],
    ) -> list[ProviderMetrics,]:
        """Rank providers."""

        return sorted(
            providers,
            key=ProviderPerformanceAnalyzer.performance_score,
            reverse=True,
        )
