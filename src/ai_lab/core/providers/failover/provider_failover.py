"""Provider failover state."""

from dataclasses import dataclass


@dataclass(slots=True)
class ProviderFailover:
    """Provider failover information."""

    provider_name: str

    failed: bool = False

    failure_count: int = 0

    last_error: str = ""

    def mark_failed(
        self,
        message: str,
    ) -> None:
        """Mark provider failed."""

        self.failed = True
        self.failure_count += 1
        self.last_error = message

    def recover(self) -> None:
        """Recover provider."""

        self.failed = False
        self.last_error = ""
