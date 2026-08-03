"""Enterprise application event publisher."""

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_bus import EventBus
from ai_lab.core.events.publisher import Publisher


class ApplicationPublisher(Publisher):
    """Publish application events."""

    def __init__(
        self,
        event_bus: EventBus,
    ) -> None:
        self._event_bus = event_bus

    def publish(
        self,
        event: BaseEvent,
    ) -> None:
        """Publish an application event."""

        self._event_bus.publish(event)
