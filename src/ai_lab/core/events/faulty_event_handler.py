"""Enterprise faulty event handler."""

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_handler import EventHandler
from ai_lab.core.events.event_types import EventType
from ai_lab.core.exceptions.provider import ProviderError


class FaultyEventHandler(EventHandler):
    """Event handler used for exception testing."""

    @property
    def event_type(self) -> EventType:
        """Return supported event type."""

        return EventType.APPLICATION_STARTED

    def handle(
        self,
        event: BaseEvent,
    ) -> None:
        """Always raise an exception."""

        raise ProviderError(
            "Provider connection failed.",
        )
