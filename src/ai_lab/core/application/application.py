"""Enterprise application."""

from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.bootstrap.bootstrap import create_container
from ai_lab.core.events.base_event import BaseEvent
from ai_lab.core.events.event_types import EventType
from ai_lab.core.exceptions.failure_policy import FailurePolicy
from ai_lab.core.exceptions.failure_policy_manager import (
    FailurePolicyManager,
)
from ai_lab.core.exceptions.handlers import ExceptionHandler
from ai_lab.core.logging.logger import EnterpriseLogger

logger = EnterpriseLogger(__name__)


class Application:
    """Main application object."""

    def __init__(self) -> None:
        self.container = create_container()

        self.publisher = self.container.resolve(
            "publisher",
        )

        self.lifecycle_manager = self.container.resolve(
            "provider_lifecycle_manager",
        )

        self.state = ApplicationState.CREATED

    def start(self) -> None:
        """Start the application."""

        try:
            logger.info("Starting AI-Lab...")

            self.state = ApplicationState.STARTING

            self.lifecycle_manager.initialize_all()
            self.lifecycle_manager.start_all()

            health = self.lifecycle_manager.health_all()

            if not all(health.values()):
                raise RuntimeError(
                    f"Provider health check failed: {health}",
                )

            self.state = ApplicationState.RUNNING

            self.publisher.publish(
                BaseEvent(
                    event_type=EventType.APPLICATION_STARTED,
                    payload={
                        "state": self.state.value,
                    },
                ),
            )

            logger.info("Application started.")

        except Exception as error:
            ExceptionHandler.handle(error)

            decision = FailurePolicyManager.resolve(error)

            if decision.policy == FailurePolicy.CONTINUE:
                return

            if decision.policy == FailurePolicy.RETRY:
                logger.warning(
                    "Retry policy requested.",
                )
                raise

            if decision.policy == FailurePolicy.SHUTDOWN:
                logger.error(
                    "Application shutdown requested.",
                )
                self.state = ApplicationState.STOPPED
                raise

            logger.critical(
                "Application panic.",
            )
            raise

    def stop(self) -> None:
        """Stop the application."""

        try:
            logger.info("Stopping AI-Lab...")

            self.state = ApplicationState.STOPPING

            self.lifecycle_manager.stop_all()
            self.lifecycle_manager.shutdown_all()

            self.state = ApplicationState.STOPPED

            self.publisher.publish(
                BaseEvent(
                    event_type=EventType.APPLICATION_STOPPED,
                    payload={
                        "state": self.state.value,
                    },
                ),
            )

            logger.info("Application stopped.")

        except Exception as error:
            ExceptionHandler.handle(error)

            decision = FailurePolicyManager.resolve(error)

            if decision.policy == FailurePolicy.CONTINUE:
                return

            if decision.policy == FailurePolicy.RETRY:
                logger.warning(
                    "Retry policy requested.",
                )
                raise

            if decision.policy == FailurePolicy.SHUTDOWN:
                logger.error(
                    "Application shutdown requested.",
                )
                self.state = ApplicationState.STOPPED
                raise

            logger.critical(
                "Application panic.",
            )
            raise
