"""Restricted operation-scoped access to one composed provider runtime."""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import InitVar, dataclass, field
from types import MappingProxyType
from typing import Any

from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
)


def _require_runtime_identity(identity: object) -> str:
    if not isinstance(identity, str) or not identity.strip():
        raise ValueError(
            "runtime_instance_identity must be a non-empty string.",
        )

    return identity


def _require_logical_provider_identity(identity: object) -> str:
    if not isinstance(identity, str) or not identity.strip():
        raise ValueError(
            "logical_provider_identity must be a non-empty string.",
        )

    return identity


@dataclass(frozen=True, slots=True)
class ProviderRuntimeAccess:
    """Expose identity and synchronous execution without provider ownership."""

    logical_provider_identity: str
    runtime_instance_identity: str
    execute_operation: InitVar[Callable[..., Any]]
    _execute_operation: Callable[..., Any] = field(
        init=False,
        repr=False,
        compare=False,
    )

    def __post_init__(self, execute_operation: Callable[..., Any]) -> None:
        """Validate the restricted access contract."""

        _require_logical_provider_identity(self.logical_provider_identity)
        _require_runtime_identity(self.runtime_instance_identity)

        if not callable(execute_operation):
            raise TypeError("execute_operation must be callable.")

        object.__setattr__(self, "_execute_operation", execute_operation)

    @property
    def acquisition_metadata(self) -> Mapping[str, str]:
        """Return the complete non-secret acquisition metadata."""

        return MappingProxyType(
            {
                "logical_provider_identity": self.logical_provider_identity,
                "runtime_instance_identity": self.runtime_instance_identity,
            },
        )

    def execute(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> Any:
        """Execute synchronously through the restricted runtime capability."""

        return self._execute_operation(prompt, **kwargs)


type ProviderRuntimeAcquirer = Callable[[], ProviderRuntimeAccess]


def create_provider_runtime_acquirer(
    binding: ProviderRuntimeBinding,
    *,
    is_eligible: Callable[[], bool],
) -> ProviderRuntimeAcquirer:
    """Create an owner-backed acquisition boundary for one bound runtime."""

    provider = binding.provider
    logical_identity = _require_logical_provider_identity(provider.provider_name)
    runtime_identity = _require_runtime_identity(binding.runtime_instance_identity)

    def acquire() -> ProviderRuntimeAccess:
        try:
            eligible = is_eligible()
        except Exception:
            raise RuntimeError("Provider runtime acquisition failed.") from None

        if not eligible:
            raise RuntimeError("No eligible provider runtime is available.")

        return ProviderRuntimeAccess(
            logical_provider_identity=logical_identity,
            runtime_instance_identity=runtime_identity,
            execute_operation=provider.generate,
        )

    return acquire


__all__ = [
    "ProviderRuntimeAccess",
    "ProviderRuntimeAcquirer",
    "create_provider_runtime_acquirer",
]
