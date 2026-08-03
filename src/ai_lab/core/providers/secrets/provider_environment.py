"""Provider environment helper."""

import os


class ProviderEnvironment:
    """Read provider settings from environment variables."""

    @staticmethod
    def get(
        name: str,
        default: str = "",
    ) -> str:
        """Return an environment variable."""

        return os.getenv(
            name,
            default,
        )
