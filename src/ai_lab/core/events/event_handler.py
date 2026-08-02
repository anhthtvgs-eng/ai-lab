"""Enterprise event handler."""

from abc import ABC, abstractmethod

from ai_lab.core.events.event_types import EventType


class EventHandler(ABC):
    """Base class for all event handlers."""

    @abstractmethod
    def handle(
        self,
        event: EventType,
    ) -> None:
        """Handle an event."""

    @property
    @abstractmethod
    def event_type(self) -> EventType:
        """Return supported event type."""
