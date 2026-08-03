"""Enterprise provider configuration loader."""

from ai_lab.core.providers.config.provider_config import (
    ProviderConfig,
)


class ProviderConfigLoader:
    """Load provider configuration."""

    @staticmethod
    def load_mock() -> ProviderConfig:
        """Load Mock Provider configuration."""

        return ProviderConfig(
            provider_name="Mock",
            provider_type="LLM",
            model="mock-model",
            endpoint="http://localhost",
            timeout=60,
            retry_count=3,
            temperature=0.0,
            max_tokens=4096,
            enabled=True,
        )
