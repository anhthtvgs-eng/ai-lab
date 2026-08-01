"""Enterprise failure decision."""

from dataclasses import dataclass

from ai_lab.core.exceptions.failure_policy import FailurePolicy


@dataclass(slots=True)
class FailureDecision:
    """Decision returned by the failure policy manager."""

    policy: FailurePolicy

    retry: bool = False

    retry_count: int = 0

    shutdown: bool = False
