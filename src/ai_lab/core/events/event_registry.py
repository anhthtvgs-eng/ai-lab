"""Enterprise event registry."""

from ai_lab.core.events.event_handler import EventHandler
from ai_lab.core.events.event_types import EventType


class EventRegistry:
    """Registry of all event handlers."""

    def __init__(self) -> None:
        self._handlers: dict[
            EventType,
            list[EventHandler],
        ] = {}

    def register(
        self,
        handler: EventHandler,
    ) -> None:
        """Register an event handler."""

        self._handlers.setdefault(
            handler.event_type,
            [],
        ).append(handler)

    def unregister(
        self,
        handler: EventHandler,
    ) -> None:
        """Remove an event handler."""

        handlers = self._handlers.get(
            handler.event_type,
        )

        if handlers is None:
            return

        if handler in handlers:
            handlers.remove(handler)

        if not handlers:
            del self._handlers[handler.event_type]

    def get_handlers(
        self,
        event_type: EventType,
    ) -> list[EventHandler]:
        """Return handlers for an event."""

        return self._handlers.get(
            event_type,
            [],
        )

    def has_handlers(
        self,
        event_type: EventType,
    ) -> bool:
        """Return True if handlers exist."""

        return event_type in self._handlers

    def clear(self) -> None:
        """Remove every registered handler."""

        self._handlers.clear()
