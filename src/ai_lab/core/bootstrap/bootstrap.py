"""Application bootstrap."""

from ai_lab.core.configuration.settings import settings
from ai_lab.core.container.container import Container
from ai_lab.core.events.event_bus import EventBus
from ai_lab.core.events.event_dispatcher import EventDispatcher
from ai_lab.core.events.event_registry import EventRegistry
from ai_lab.core.events.logging_event_handler import LoggingEventHandler
from ai_lab.core.providers.factory.provider_factory import ProviderFactory
from ai_lab.core.providers.manager.provider_lifecycle_manager import (
    ProviderLifecycleManager,
)
from ai_lab.core.providers.provider_manager import ProviderManager
from ai_lab.core.providers.runtime.provider_runtime_config_builder import (
    ProviderRuntimeConfigBuilder,
)
from ai_lab.core.providers.runtime.provider_runtime_metadata import (
    ProviderRuntimeMetadata,
)
from ai_lab.core.registry.providers import Providers
from ai_lab.core.registry.registrar import Registrar


def create_container() -> Container:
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

    return container
