"""Enterprise dummy event handler."""

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_handler import EventHandler
from ai_lab.core.events.event_types import EventType
from ai_lab.core.logging.logger import EnterpriseLogger

logger = EnterpriseLogger(__name__)


class DummyEventHandler(EventHandler):
    """Dummy handler used for dispatcher validation."""

    @property
    def event_type(self) -> EventType:
        """Return supported event type."""
        return EventType.APPLICATION_STARTED

    def handle(
        self,
        event: BaseEvent,
    ) -> None:
        """Handle an event."""

        logger.info(
            f"Dummy handler received: {event.event_type.value}",
        )
