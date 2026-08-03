"""Enterprise event publisher."""

from abc import ABC, abstractmethod

from ai_lab.core.events.base_event import BaseEvent


class Publisher(ABC):
    """Base class for all event publishers."""

    @abstractmethod
    def publish(
        self,
        event: BaseEvent,
    ) -> None:
        """Publish an event."""
