"""Application bootstrap."""

from collections.abc import Callable
from uuid import uuid4

from ai_lab.core.configuration.settings import settings
from ai_lab.core.container.container import Container
from ai_lab.core.events.event_bus import EventBus
from ai_lab.core.events.event_dispatcher import EventDispatcher
from ai_lab.core.events.event_registry import EventRegistry
from ai_lab.core.events.logging_event_handler import LoggingEventHandler
from ai_lab.core.providers.factory.provider_factory import ProviderFactory
from ai_lab.core.providers.failover.provider_failover_manager import (
    ProviderFailoverManager,
)
from ai_lab.core.providers.health import ProviderHealthMonitor
from ai_lab.core.providers.health.provider_health_access import (
    create_provider_health_acquirer,
)
from ai_lab.core.providers.load_balancer.provider_load_balancer import (
    ProviderLoadBalancer,
)
from ai_lab.core.providers.manager.provider_lifecycle_manager import (
    ProviderLifecycleManager,
)
from ai_lab.core.providers.provider_manager import ProviderManager
from ai_lab.core.providers.registry.provider_registry import ProviderRegistry
from ai_lab.core.providers.router.provider_router import ProviderRouter
from ai_lab.core.providers.runtime.provider_runtime_access import (
    create_provider_runtime_acquirer,
)
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
    validate_provider_runtime_bindings,
)
from ai_lab.core.providers.runtime.provider_runtime_config_builder import (
    ProviderRuntimeConfigBuilder,
)
from ai_lab.core.providers.runtime.provider_runtime_metadata import (
    ProviderRuntimeMetadata,
)
from ai_lab.core.providers.state.provider_state import ProviderState
from ai_lab.core.providers.telemetry.provider_metrics_collector import (
    ProviderMetricsCollector,
)
from ai_lab.core.registry.providers import Providers
from ai_lab.core.registry.registrar import Registrar


def _generate_runtime_instance_identity() -> str:
    """Generate one opaque identity for the current Application path."""

    return str(uuid4())


def create_container(
    *,
    identity_factory: Callable[[], str] | None = None,
) -> Container:
    """Create and initialize the application container."""

    container = Container()

    registrar = Registrar(container)
    providers = Providers(container)

    providers.register_defaults()

    registrar.register(
        "container",
        container,
    )

    registrar.register(
        "settings",
        settings,
    )

    #
    # Event Framework
    #

    registry = EventRegistry()

    registry.register(
        LoggingEventHandler(),
    )

    dispatcher = EventDispatcher(
        registry,
    )

    event_bus = EventBus(
        dispatcher,
    )

    registrar.register(
        "publisher",
        event_bus,
    )

    registrar.register(
        "event_bus",
        event_bus,
    )

    #
    # Provider Framework
    #

    runtime_config = ProviderRuntimeConfigBuilder.build(
        "mock",
    )

    runtime_metadata = ProviderRuntimeMetadata.from_config(
        runtime_config.config,
    )

    provider = ProviderFactory.create(
        runtime_config,
    )

    generate_identity = identity_factory or _generate_runtime_instance_identity

    candidate_bindings = (
        ProviderRuntimeBinding(
            provider=provider,
            runtime_instance_identity=generate_identity(),
        ),
    )

    runtime_bindings = validate_provider_runtime_bindings(
        candidate_bindings,
    )

    provider_manager = ProviderManager()

    provider_lifecycle_manager = ProviderLifecycleManager()

    provider_manager.register(
        provider,
    )

    provider_lifecycle_manager.register(
        provider,
    )

    registrar.register(
        "provider_manager",
        provider_manager,
    )

    registrar.register(
        "provider_lifecycle_manager",
        provider_lifecycle_manager,
    )

    registrar.register(
        "provider_runtime_metadata",
        runtime_metadata,
    )

    registrar.register(
        "provider",
        provider,
    )

    registrar.register(
        "provider_runtime_bindings",
        runtime_bindings,
    )

    provider_health_monitor = ProviderHealthMonitor()

    registrar.register(
        "provider_health_monitor",
        provider_health_monitor,
    )

    provider_registry = ProviderRegistry()
    provider_registry.register(
        provider.provider_name,
        type(provider),
    )

    def is_provider_eligible() -> bool:
        return provider.state is ProviderState.RUNNING

    acquire_runtime = create_provider_runtime_acquirer(
        runtime_bindings[0],
        is_eligible=is_provider_eligible,
    )

    acquire_health = create_provider_health_acquirer(
        runtime_bindings[0],
        provider_health_monitor,
        is_eligible=is_provider_eligible,
    )

    provider_router = ProviderRouter(
        registry=provider_registry,
        health_monitor=provider_health_monitor,
        metrics=ProviderMetricsCollector(),
        load_balancer=ProviderLoadBalancer(),
        failover=ProviderFailoverManager(),
        acquire_runtime=acquire_runtime,
        acquire_health=acquire_health,
    )

    registrar.register(
        "provider_router",
        provider_router,
    )

    return container
