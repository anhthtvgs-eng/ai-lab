"""Application bootstrap."""

from ai_lab.core.configuration.settings import settings
from ai_lab.core.container.container import Container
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

    return container
