"""Enterprise event dispatcher."""

from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_registry import EventRegistry
from ai_lab.core.exceptions.failure_policy import FailurePolicy
from ai_lab.core.exceptions.failure_policy_manager import FailurePolicyManager
from ai_lab.core.exceptions.handlers import ExceptionHandler
from ai_lab.core.logging.logger import EnterpriseLogger

logger = EnterpriseLogger(__name__)


class EventDispatcher:
    """Dispatch events to registered handlers."""

    def __init__(
        self,
        registry: EventRegistry,
    ) -> None:
        self._registry = registry

    def dispatch(
        self,
        event: BaseEvent,
    ) -> None:
        """Dispatch an event."""

        handlers = self._registry.get_handlers(
            event.event_type,
        )

        for handler in handlers:
            try:
                handler.handle(event)

            except Exception as error:
                result = ExceptionHandler.handle(
                    error,
                )

                decision = FailurePolicyManager.resolve(
                    error,
                )

                if decision.policy == FailurePolicy.CONTINUE:
                    continue

                if decision.policy == FailurePolicy.RETRY:
                    last_error: Exception | None = None

                    for attempt in range(
                        1,
                        decision.retry_count + 1,
                    ):
                        try:
                            handler.handle(event)
                            break

                        except Exception as retry_error:
                            last_error = retry_error

                            logger.warning(
                                (
                                    f"Retry {attempt}/"
                                    f"{decision.retry_count} failed: "
                                    f"{retry_error}"
                                ),
                            )

                    else:
                        raise RuntimeError(
                            (f"Dispatcher retry limit exceeded: {result.error_code}"),
                        ) from last_error

                    continue

                if decision.shutdown:
                    raise RuntimeError(
                        f"Dispatcher stopped: {result.error_code}",
                    ) from error
