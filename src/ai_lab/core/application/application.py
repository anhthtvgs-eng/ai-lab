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
from ai_lab.core.providers.health import (
    ProviderHealthMonitor,
    ProviderHealthOutcome,
)
from ai_lab.core.providers.router.provider_router import ProviderRouter
from ai_lab.core.providers.runtime.provider_runtime_binding import (
    ProviderRuntimeBinding,
)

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

        self.runtime_bindings: tuple[ProviderRuntimeBinding, ...] = (
            self.container.resolve(
                "provider_runtime_bindings",
            )
        )

        self.health_monitor: ProviderHealthMonitor = self.container.resolve(
            "provider_health_monitor",
        )

        self.router: ProviderRouter = self.container.resolve(
            "provider_router",
        )

        self.state = ApplicationState.CREATED

    def _require_canonical_readiness(self) -> None:
        """Fail closed unless every bound provider is canonically healthy."""

        if not self.runtime_bindings:
            raise RuntimeError(
                "Application readiness requires a provider runtime binding.",
            )

        for binding in self.runtime_bindings:
            identity = binding.runtime_instance_identity

            if not isinstance(identity, str) or not identity.strip():
                raise RuntimeError(
                    "Provider runtime binding has an invalid identity.",
                )

            observation = self.health_monitor.check(
                binding.provider,
                runtime_instance_identity=identity,
            )

            if observation.runtime_instance_identity != identity:
                raise RuntimeError(
                    "Provider Health runtime identity does not match its binding.",
                )

            if observation.provider_name != binding.provider.provider_name:
                raise RuntimeError(
                    "Provider Health logical identity does not match its binding.",
                )

            if observation.outcome is not ProviderHealthOutcome.HEALTHY:
                raise RuntimeError(
                    "Provider canonical readiness check failed.",
                )

    def start(self) -> None:
        """Start the application."""

        try:
            logger.info("Starting AI-Lab...")

            self.state = ApplicationState.STARTING

            self.lifecycle_manager.initialize_all()
            self.lifecycle_manager.start_all()

            self._require_canonical_readiness()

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
