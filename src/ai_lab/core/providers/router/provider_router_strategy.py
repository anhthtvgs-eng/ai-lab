"""Enterprise provider router strategies."""

from enum import StrEnum


class ProviderRouterStrategy(StrEnum):
    """Provider routing strategies."""

    ROUND_ROBIN = "round_robin"

    PERFORMANCE = "performance"

    FAILOVER = "failover"

    RANDOM = "random"

    PRIORITY = "priority"

    HEALTHY = "healthy"
