"""Enterprise provider secret manager."""

from ai_lab.core.providers.secrets.provider_environment import (
    ProviderEnvironment,
)
from ai_lab.core.providers.secrets.provider_secret import (
    ProviderSecret,
)


class ProviderSecretManager:
    """Manage provider secrets."""

    @staticmethod
    def load_mock() -> ProviderSecret:
        """Load Mock Provider secret."""

        return ProviderSecret(
            api_key=ProviderEnvironment.get(
                "AI_LAB_MOCK_API_KEY",
                "mock-api-key",
            ),
            organization=ProviderEnvironment.get(
                "AI_LAB_MOCK_ORGANIZATION",
            ),
            project=ProviderEnvironment.get(
                "AI_LAB_MOCK_PROJECT",
            ),
        )
