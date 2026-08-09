"""Mock provider implementation."""

from typing import Any

from ai_lab.core.providers.base_provider import BaseProvider
from ai_lab.core.providers.lifecycle.provider_lifecycle import (
    ProviderLifecycle,
)
from ai_lab.core.providers.state.provider_state import (
    ProviderState,
)


class MockProvider(
    BaseProvider,
    ProviderLifecycle,
):
    """Mock AI provider."""

    def __init__(self) -> None:
        """Initialize provider instance."""

        self._state = ProviderState.CREATED
        self._is_shutdown = False

    @property
    def state(self) -> ProviderState:
        """Return current provider state."""

        return self._state

    @property
    def provider_name(self) -> str:
        """Return provider name."""

        return "Mock"

    @property
    def provider_type(self) -> str:
        """Return provider type."""

        return "LLM"

    def initialize(self) -> None:
        """Initialize provider."""

        if self._is_shutdown:
            raise RuntimeError(
                "Provider is shut down.",
            )

        self._state = ProviderState.INITIALIZING

        self._state = ProviderState.READY

    def start(self) -> None:
        """Start provider."""

        if self._state != ProviderState.READY:
            raise RuntimeError(
                "Provider is not ready.",
            )

        self._state = ProviderState.RUNNING

    def stop(self) -> None:
        """Stop provider."""

        self._state = ProviderState.STOPPING

        self._state = ProviderState.STOPPED

    def shutdown(self) -> None:
        """Shutdown provider."""

        self._state = ProviderState.STOPPED
        self._is_shutdown = True

    def health_check(self) -> bool:
        """Return provider health."""

        return self._state in {
            ProviderState.READY,
            ProviderState.RUNNING,
        }

    def generate(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> str:
        """Generate mock response."""

        if self._state != ProviderState.RUNNING:
            raise RuntimeError(
                "Provider is not running.",
            )

        return f"Mock Provider Response\nPrompt: {prompt}"
