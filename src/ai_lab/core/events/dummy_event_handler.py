"""Dummy event handler."""

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_handler import EventHandler
from ai_lab.core.events.event_types import EventType


class DummyEventHandler(EventHandler):
    """Test handler."""

    @property
    def event_type(self) -> EventType:
        return EventType.APPLICATION_STARTED

    def handle(
        self,
        event: BaseEvent,
    ) -> None:
        pass
