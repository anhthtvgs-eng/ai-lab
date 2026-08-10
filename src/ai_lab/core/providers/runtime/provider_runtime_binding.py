"""Application-scope provider runtime binding."""

from collections.abc import Sequence
from dataclasses import dataclass

from ai_lab.core.providers.base_provider import BaseProvider


def _validate_runtime_instance_identity(identity: object) -> str:
    """Return one valid opaque runtime identity or fail explicitly."""

    if not isinstance(identity, str) or not identity.strip():
        raise ValueError(
            "runtime_instance_identity must be a non-empty string.",
        )

    return identity


@dataclass(frozen=True, slots=True)
class ProviderRuntimeBinding:
    """Associate one provider instance with its immutable opaque identity."""

    provider: BaseProvider
    runtime_instance_identity: str

    def __post_init__(self) -> None:
        """Enforce the binding-local identity contract."""

        _validate_runtime_instance_identity(
            self.runtime_instance_identity,
        )


def validate_provider_runtime_bindings(
    candidates: Sequence[ProviderRuntimeBinding],
) -> tuple[ProviderRuntimeBinding, ...]:
    """Validate one complete local candidate set before runtime exposure."""

    validated = tuple(candidates)
    identities: set[str] = set()

    for binding in validated:
        identity = _validate_runtime_instance_identity(
            binding.runtime_instance_identity,
        )

        if identity in identities:
            raise ValueError(
                "Duplicate runtime_instance_identity in Application runtime scope.",
            )

        identities.add(identity)

    return validated


__all__ = ["ProviderRuntimeBinding"]
