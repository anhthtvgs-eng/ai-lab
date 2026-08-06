"""Failure policy manager classification tests."""

from ai_lab.core.exceptions.configuration import ConfigurationError
from ai_lab.core.exceptions.container import ContainerError
from ai_lab.core.exceptions.failure_policy import FailurePolicy
from ai_lab.core.exceptions.failure_policy_manager import (
    FailurePolicyManager,
)
from ai_lab.core.exceptions.mcp import MCPError
from ai_lab.core.exceptions.plugin import PluginError
from ai_lab.core.exceptions.provider import ProviderError
from ai_lab.core.exceptions.workflow import WorkflowError


def test_configuration_error_maps_to_shutdown() -> None:
    """Configuration errors require application shutdown."""

    decision = FailurePolicyManager.resolve(
        ConfigurationError("configuration failure"),
    )

    assert decision.policy == FailurePolicy.SHUTDOWN
    assert decision.retry is False
    assert decision.retry_count == 0
    assert decision.shutdown is True


def test_container_error_maps_to_shutdown() -> None:
    """Container errors require application shutdown."""

    decision = FailurePolicyManager.resolve(
        ContainerError("container failure"),
    )

    assert decision.policy == FailurePolicy.SHUTDOWN
    assert decision.retry is False
    assert decision.retry_count == 0
    assert decision.shutdown is True


def test_provider_error_maps_to_retry() -> None:
    """Provider errors are retryable."""

    decision = FailurePolicyManager.resolve(
        ProviderError("provider failure"),
    )

    assert decision.policy == FailurePolicy.RETRY
    assert decision.retry is True
    assert decision.retry_count == 3
    assert decision.shutdown is False


def test_mcp_error_maps_to_retry() -> None:
    """MCP errors are retryable."""

    decision = FailurePolicyManager.resolve(
        MCPError("MCP failure"),
    )

    assert decision.policy == FailurePolicy.RETRY
    assert decision.retry is True
    assert decision.retry_count == 3
    assert decision.shutdown is False


def test_plugin_error_maps_to_continue() -> None:
    """Plugin errors do not require application shutdown."""

    decision = FailurePolicyManager.resolve(
        PluginError("plugin failure"),
    )

    assert decision.policy == FailurePolicy.CONTINUE
    assert decision.retry is False
    assert decision.retry_count == 0
    assert decision.shutdown is False


def test_workflow_error_maps_to_continue() -> None:
    """Workflow errors do not require application shutdown."""

    decision = FailurePolicyManager.resolve(
        WorkflowError("workflow failure"),
    )

    assert decision.policy == FailurePolicy.CONTINUE
    assert decision.retry is False
    assert decision.retry_count == 0
    assert decision.shutdown is False


def test_unexpected_exception_maps_to_panic() -> None:
    """Unexpected exceptions map to PANIC."""

    decision = FailurePolicyManager.resolve(
        RuntimeError("unexpected failure"),
    )

    assert decision.policy == FailurePolicy.PANIC
    assert decision.retry is False
    assert decision.retry_count == 0
    assert decision.shutdown is True
