"""Restricted operation-scoped access to canonical provider Health."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import InitVar, dataclass, field

from ai_lab.core.providers.health.provider_health import ProviderHealth
from ai_lab.core.providers.health.provider_health_monitor import ProviderHealthMonitor
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
)


def _require_identity(identity: object, *, name: str) -> str:
    if not isinstance(identity, str) or not identity.strip():
        raise ValueError(f"{name} must be a non-empty string.")

    return identity


@dataclass(frozen=True, slots=True)
class ProviderHealthAccess:
    """Expose identity and one synchronous observation without runtime authority."""

    logical_provider_identity: str
    runtime_instance_identity: str
    observe_operation: InitVar[Callable[[], ProviderHealth]]
    _observe_operation: Callable[[], ProviderHealth] = field(
        init=False,
        repr=False,
        compare=False,
    )

    def __post_init__(self, observe_operation: Callable[[], ProviderHealth]) -> None:
        """Validate the restricted observation contract."""

        _require_identity(
            self.logical_provider_identity,
            name="logical_provider_identity",
        )
        _require_identity(
            self.runtime_instance_identity,
            name="runtime_instance_identity",
        )

        if not callable(observe_operation):
            raise TypeError("observe_operation must be callable.")

        object.__setattr__(self, "_observe_operation", observe_operation)

    def observe(self) -> ProviderHealth:
        """Return one eager point-in-time canonical Health observation."""

        return self._observe_operation()


type ProviderHealthAcquirer = Callable[[], ProviderHealthAccess]


def create_provider_health_acquirer(
    binding: ProviderRuntimeBinding,
    monitor: ProviderHealthMonitor,
    *,
    is_eligible: Callable[[], bool],
) -> ProviderHealthAcquirer:
    """Create an owner-backed acquisition boundary for one bound runtime."""

    provider = binding.provider
    logical_identity = _require_identity(
        provider.provider_name,
        name="logical_provider_identity",
    )
    runtime_identity = _require_identity(
        binding.runtime_instance_identity,
        name="runtime_instance_identity",
    )

    def acquire() -> ProviderHealthAccess:
        try:
            eligible = is_eligible()
        except Exception:
            raise RuntimeError("Provider Health acquisition failed.") from None

        if not eligible:
            raise RuntimeError("No eligible provider Health access is available.")

        return ProviderHealthAccess(
            logical_provider_identity=logical_identity,
            runtime_instance_identity=runtime_identity,
            observe_operation=lambda: monitor.check(
                provider,
                runtime_instance_identity=runtime_identity,
            ),
        )

    return acquire


__all__ = [
    "ProviderHealthAccess",
    "ProviderHealthAcquirer",
    "create_provider_health_acquirer",
]
