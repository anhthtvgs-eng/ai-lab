"""Provider load balancing strategies."""

from enum import StrEnum


class ProviderStrategy(StrEnum):
    """Supported provider load balancing strategies."""

    BEST = "best"

    RANDOM = "random"

    ROUND_ROBIN = "round_robin"
