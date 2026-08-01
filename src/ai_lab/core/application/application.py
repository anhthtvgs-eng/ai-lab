"""Enterprise application."""

from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.bootstrap.bootstrap import create_container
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
        self.state = ApplicationState.CREATED

    def start(self) -> None:
        """Start the application."""

        try:
            logger.info("Starting AI-Lab...")

            self.state = ApplicationState.RUNNING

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

            #
            # Future cleanup operations
            #
            # - Plugins
            # - MCP
            # - Providers
            # - Container
            #

            self.state = ApplicationState.STOPPED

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
