"""Contract tests for provider lifecycle manager."""

from ai_lab.core.providers.manager.provider_lifecycle_manager import (
    ProviderLifecycleManager,
)


class FakeProvider:
    """Fake provider implementing the lifecycle protocol."""

    def __init__(
        self,
        name: str,
        healthy: bool = True,
    ) -> None:
        self._name = name
        self._healthy = healthy
        self.calls: list[str] = []

    @property
    def provider_name(self) -> str:
        """Return provider name."""
        return self._name

    def initialize(self) -> None:
        """Record initialization."""
        self.calls.append("initialize")

    def start(self) -> None:
        """Record start."""
        self.calls.append("start")

    def stop(self) -> None:
        """Record stop."""
        self.calls.append("stop")

    def shutdown(self) -> None:
        """Record shutdown."""
        self.calls.append("shutdown")

    def health_check(self) -> bool:
        """Return configured health."""
        self.calls.append("health_check")
        return self._healthy


def test_register_and_providers() -> None:
    """Manager registers and returns providers."""

    manager = ProviderLifecycleManager()

    provider = FakeProvider("Alpha")

    manager.register(provider)

    assert manager.providers() == [provider]


def test_single_provider_lifecycle_delegation() -> None:
    """Manager delegates lifecycle operations to provider."""

    manager = ProviderLifecycleManager()
    provider = FakeProvider("Alpha")

    manager.initialize(provider)
    manager.start(provider)
    manager.stop(provider)
    manager.shutdown(provider)

    assert provider.calls == [
        "initialize",
        "start",
        "stop",
        "shutdown",
    ]


def test_single_provider_health() -> None:
    """Manager delegates health checks."""

    manager = ProviderLifecycleManager()
    provider = FakeProvider("Alpha", healthy=True)

    assert manager.health(provider) is True
    assert provider.calls == ["health_check"]


def test_initialize_all() -> None:
    """Manager initializes every registered provider."""

    manager = ProviderLifecycleManager()

    alpha = FakeProvider("Alpha")
    beta = FakeProvider("Beta")

    manager.register(alpha)
    manager.register(beta)

    manager.initialize_all()

    assert alpha.calls == ["initialize"]
    assert beta.calls == ["initialize"]


def test_start_all() -> None:
    """Manager starts every registered provider."""

    manager = ProviderLifecycleManager()

    alpha = FakeProvider("Alpha")
    beta = FakeProvider("Beta")

    manager.register(alpha)
    manager.register(beta)

    manager.start_all()

    assert alpha.calls == ["start"]
    assert beta.calls == ["start"]


def test_stop_all() -> None:
    """Manager stops every registered provider."""

    manager = ProviderLifecycleManager()

    alpha = FakeProvider("Alpha")
    beta = FakeProvider("Beta")

    manager.register(alpha)
    manager.register(beta)

    manager.stop_all()

    assert alpha.calls == ["stop"]
    assert beta.calls == ["stop"]


def test_shutdown_all() -> None:
    """Manager shuts down every registered provider."""

    manager = ProviderLifecycleManager()

    alpha = FakeProvider("Alpha")
    beta = FakeProvider("Beta")

    manager.register(alpha)
    manager.register(beta)

    manager.shutdown_all()

    assert alpha.calls == ["shutdown"]
    assert beta.calls == ["shutdown"]


def test_health_all() -> None:
    """Manager returns health status for all providers."""

    manager = ProviderLifecycleManager()

    alpha = FakeProvider("Alpha", healthy=True)
    beta = FakeProvider("Beta", healthy=False)

    manager.register(alpha)
    manager.register(beta)

    result = manager.health_all()

    assert result == {
        "Alpha": True,
        "Beta": False,
    }

    assert alpha.calls == ["health_check"]
    assert beta.calls == ["health_check"]


def test_lifecycle_sequence_for_registered_provider() -> None:
    """Registered provider can execute the complete lifecycle sequence."""

    manager = ProviderLifecycleManager()
    provider = FakeProvider("Alpha")

    manager.register(provider)

    manager.initialize_all()
    manager.start_all()
    manager.health_all()
    manager.stop_all()
    manager.shutdown_all()

    assert provider.calls == [
        "initialize",
        "start",
        "health_check",
        "stop",
        "shutdown",
    ]
