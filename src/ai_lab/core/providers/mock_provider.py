"""Mock provider implementation."""

from typing import Any

from ai_lab.core.providers.base_provider import BaseProvider


class MockProvider(BaseProvider):
    """Mock AI provider."""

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

    def shutdown(self) -> None:
        """Shutdown provider."""

    def health_check(self) -> bool:
        """Return provider health."""
        return True

    def generate(
        self,
        prompt: str,
        **kwargs: Any,
    ) -> str:
        """Generate mock response."""

        return f"Mock Provider Response\nPrompt: {prompt}"
