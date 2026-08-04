"""Enterprise event handler."""

from abc import ABC, abstractmethod

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_types import EventType


class EventHandler(ABC):
    """Base class for all event handlers."""

    @abstractmethod
    def handle(
        self,
        event: BaseEvent,
    ) -> None:
        """Handle an event."""

    @property
    @abstractmethod
    def event_type(self) -> EventType:
        """Return supported event type."""
