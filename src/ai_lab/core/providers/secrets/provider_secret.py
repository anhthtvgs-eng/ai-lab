"""Enterprise provider secret."""

from dataclasses import dataclass


@dataclass(slots=True)
class ProviderSecret:
    """Provider secret information."""

    api_key: str = ""

    organization: str = ""

    project: str = ""
