"""Enterprise failure policy manager."""

from ai_lab.core.exceptions.configuration import ConfigurationError
from ai_lab.core.exceptions.container import ContainerError
from ai_lab.core.exceptions.failure_decision import FailureDecision
from ai_lab.core.exceptions.failure_policy import FailurePolicy
from ai_lab.core.exceptions.mcp import MCPError
from ai_lab.core.exceptions.plugin import PluginError
from ai_lab.core.exceptions.provider import ProviderError
from ai_lab.core.exceptions.workflow import WorkflowError


class FailurePolicyManager:
    """Maps application exceptions to failure decisions."""

    @staticmethod
    def resolve(error: Exception) -> FailureDecision:
        """Resolve the failure policy for an exception."""

        if isinstance(error, ConfigurationError):
            return FailureDecision(
                policy=FailurePolicy.SHUTDOWN,
                shutdown=True,
            )

        if isinstance(error, ContainerError):
            return FailureDecision(
                policy=FailurePolicy.SHUTDOWN,
                shutdown=True,
            )

        if isinstance(error, ProviderError):
            return FailureDecision(
                policy=FailurePolicy.RETRY,
                retry=True,
                retry_count=3,
            )

        if isinstance(error, MCPError):
            return FailureDecision(
                policy=FailurePolicy.RETRY,
                retry=True,
                retry_count=3,
            )

        if isinstance(error, PluginError):
            return FailureDecision(
                policy=FailurePolicy.CONTINUE,
            )

        if isinstance(error, WorkflowError):
            return FailureDecision(
                policy=FailurePolicy.CONTINUE,
            )

        return FailureDecision(
            policy=FailurePolicy.PANIC,
            shutdown=True,
        )
