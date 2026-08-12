"""Enterprise provider metrics collector."""

from __future__ import annotations

from ai_lab.core.providers.metrics.provider_metrics import ProviderMetrics


class ProviderMetricsCollector:
    """Collect metrics from all providers."""

    def __init__(self) -> None:
        """Initialize collector."""

        self._metrics: dict[
            tuple[str, str | None],
            ProviderMetrics,
        ] = {}

    def metrics(
        self,
        provider_name: str,
        *,
        runtime_instance_identity: str | None = None,
    ) -> ProviderMetrics:
        """Return metrics for provider."""

        key = (provider_name, runtime_instance_identity)

        if key not in self._metrics:
            self._metrics[key] = ProviderMetrics.create(
                provider_name,
                runtime_instance_identity=runtime_instance_identity,
            )

        return self._metrics[key]

    def providers(
        self,
    ) -> list[str]:
        """Return registered providers."""

        return sorted(
            {provider_name for provider_name, _ in self._metrics},
        )

    def record_success(
        self,
        provider_name: str,
        latency_ms: float,
        tokens: int | None = None,
        *,
        runtime_instance_identity: str | None = None,
    ) -> None:
        """Record successful request."""

        self.metrics(
            provider_name,
            runtime_instance_identity=runtime_instance_identity,
        ).record_success(
            latency_ms=latency_ms,
            tokens=tokens,
        )

    def record_failure(
        self,
        provider_name: str,
        latency_ms: float,
        *,
        runtime_instance_identity: str | None = None,
    ) -> None:
        """Record failed request."""

        self.metrics(
            provider_name,
            runtime_instance_identity=runtime_instance_identity,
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
        """Return the name-only compatibility metrics summary."""

        return dict(
            sorted(
                (
                    provider_name,
                    metrics,
                )
                for (
                    provider_name,
                    runtime_instance_identity,
                ), metrics in self._metrics.items()
                if runtime_instance_identity is None
            ),
        )
