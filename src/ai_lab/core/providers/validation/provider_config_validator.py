"""Enterprise provider configuration validator."""

from ai_lab.core.providers.config.provider_config import (
    ProviderConfig,
)


class ProviderConfigValidator:
    """Validate provider configuration."""

    @staticmethod
    def validate(
        config: ProviderConfig,
    ) -> None:
        """Validate provider configuration."""

        if not config.provider_name:
            raise ValueError(
                "Provider name is required.",
            )

        if not config.provider_type:
            raise ValueError(
                "Provider type is required.",
            )

        if not config.model:
            raise ValueError(
                "Provider model is required.",
            )

        if not config.endpoint:
            raise ValueError(
                "Provider endpoint is required.",
            )

        if config.timeout <= 0:
            raise ValueError(
                "Timeout must be positive.",
            )

        if config.retry_count < 0:
            raise ValueError(
                "Retry count cannot be negative.",
            )

        if config.max_tokens <= 0:
            raise ValueError(
                "Max tokens must be positive.",
            )

        if not (0.0 <= config.temperature <= 2.0):
            raise ValueError(
                "Temperature must be between 0.0 and 2.0.",
            )
