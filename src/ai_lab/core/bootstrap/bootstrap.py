"""Application bootstrap."""

from ai_lab.core.configuration.settings import settings
from ai_lab.core.container.container import Container
from ai_lab.core.events.event_bus import EventBus
from ai_lab.core.events.event_dispatcher import EventDispatcher
from ai_lab.core.events.event_registry import EventRegistry
from ai_lab.core.events.logging_event_handler import (
    LoggingEventHandler,
)
from ai_lab.core.registry.providers import Providers
from ai_lab.core.registry.registrar import Registrar


def create_container() -> Container:
    """Create and initialize the application container."""

    container = Container()

    registrar = Registrar(container)
    providers = Providers(container)

    providers.register_defaults()

    #
    # Event System
    #

    event_registry = EventRegistry()

    event_registry.register(
        LoggingEventHandler(),
    )

    event_dispatcher = EventDispatcher(
        event_registry,
    )

    event_bus = EventBus(
        event_dispatcher,
    )

    #
    # Core Services
    #

    registrar.register(
        "container",
        container,
    )

    registrar.register(
        "settings",
        settings,
    )

    registrar.register(
        "event_registry",
        event_registry,
    )

    registrar.register(
        "event_dispatcher",
        event_dispatcher,
    )

    registrar.register(
        "event_bus",
        event_bus,
    )

    return container
