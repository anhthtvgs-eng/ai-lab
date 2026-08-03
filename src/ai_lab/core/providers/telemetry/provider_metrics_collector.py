"""Enterprise provider metrics collector."""

from __future__ import annotations

from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics


class ProviderMetricsCollector:
    """Collect metrics from all providers."""

    def __init__(self) -> None:
        """Initialize collector."""

        self._metrics: dict[
            str,
            ProviderMetrics,
        ] = {}

    def metrics(
        self,
        provider_name: str,
    ) -> ProviderMetrics:
        """Return metrics for provider."""

        if provider_name not in self._metrics:
            self._metrics[provider_name] = ProviderMetrics.create(
                provider_name,
            )

        return self._metrics[provider_name]

    def providers(
        self,
    ) -> list[str]:
        """Return registered providers."""

        return sorted(
            self._metrics.keys(),
        )

    def record_success(
        self,
        provider_name: str,
        latency_ms: float,
        tokens: int,
    ) -> None:
        """Record successful request."""

        self.metrics(
            provider_name,
        ).record_success(
            latency_ms=latency_ms,
            tokens=tokens,
        )

    def record_failure(
        self,
        provider_name: str,
        latency_ms: float,
    ) -> None:
        """Record failed request."""

        self.metrics(
            provider_name,
        ).record_failure(
            latency_ms=latency_ms,
        )

    def reset(
        self,
    ) -> None:
        """Reset collector."""

        self._metrics.clear()

    def summary(
        self,
    ) -> dict[str, ProviderMetrics]:
        """Return metrics summary."""

        return dict(
            sorted(
                self._metrics.items(),
            ),
        )
