"""Enterprise event bus."""

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_dispatcher import EventDispatcher
from ai_lab.core.logging.logger import EnterpriseLogger

logger = EnterpriseLogger(__name__)


class EventBus:
    """Enterprise publish/subscribe event bus."""

    def __init__(
        self,
        dispatcher: EventDispatcher,
    ) -> None:
        self._dispatcher = dispatcher

    def publish(
        self,
        event: BaseEvent,
    ) -> None:
        """Publish an event."""

        logger.info(
            f"Publishing event: {event.event_type.value}",
        )

        self._dispatcher.dispatch(
            event,
        )
