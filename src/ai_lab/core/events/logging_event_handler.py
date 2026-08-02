"""Enterprise logging event handler."""

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_handler import EventHandler
from ai_lab.core.events.event_types import EventType
from ai_lab.core.logging.logger import EnterpriseLogger

logger = EnterpriseLogger(__name__)


class LoggingEventHandler(EventHandler):
    """Log application events."""

    @property
    def event_type(self) -> EventType:
        """Return supported event type."""
        return EventType.APPLICATION_STARTED

    def handle(
        self,
        event: BaseEvent,
    ) -> None:
        """Log an event."""

        logger.info(f"Event received: {event.event_type.value}")

        logger.info(f"Payload: {event.payload}")
