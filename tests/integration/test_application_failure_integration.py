"""Application failure-path integration tests."""

from __future__ import annotations

import pytest

from ai_lab.core.application.application import Application
from ai_lab.core.application.lifecycle import ApplicationState
from ai_lab.core.exceptions.configuration import ConfigurationError
from ai_lab.core.exceptions.container import ContainerError
from ai_lab.core.exceptions.mcp import MCPError
from ai_lab.core.exceptions.plugin import PluginError
from ai_lab.core.exceptions.provider import ProviderError
from ai_lab.core.exceptions.workflow import WorkflowError


@pytest.mark.parametrize(
    ("error_type", "expected_state"),
    [
        (PluginError, ApplicationState.STARTING),
        (WorkflowError, ApplicationState.STARTING),
    ],
)
def test_application_continue_failure_policy(
    error_type: type[Exception],
    expected_state: ApplicationState,
) -> None:
    """Application continues when a CONTINUE error occurs."""

    app = Application()

    provider = app.container.resolve("provider")

    def fail_initialize() -> None:
        raise error_type("simulated continue failure")

    provider.initialize = fail_initialize  # type: ignore[method-assign]

    app.start()

    assert app.state == expected_state


@pytest.mark.parametrize(
    "error_type",
    [
        ProviderError,
        MCPError,
    ],
)
def test_application_retry_failure_policy_reraises(
    error_type: type[Exception],
) -> None:
    """Application re-raises errors mapped to RETRY."""

    app = Application()

    provider = app.container.resolve("provider")

    def fail_initialize() -> None:
        raise error_type("simulated retryable failure")

    provider.initialize = fail_initialize  # type: ignore[method-assign]

    with pytest.raises(
        error_type,
        match="simulated retryable failure",
    ):
        app.start()

    assert app.state == ApplicationState.STARTING


@pytest.mark.parametrize(
    "error_type",
    [
        ConfigurationError,
        ContainerError,
    ],
)
def test_application_shutdown_failure_policy_stops_application(
    error_type: type[Exception],
) -> None:
    """Application transitions to STOPPED for SHUTDOWN errors."""

    app = Application()

    provider = app.container.resolve("provider")

    def fail_initialize() -> None:
        raise error_type("simulated shutdown failure")

    provider.initialize = fail_initialize  # type: ignore[method-assign]

    with pytest.raises(
        error_type,
        match="simulated shutdown failure",
    ):
        app.start()

    assert app.state == ApplicationState.STOPPED


def test_application_panic_failure_policy_reraises() -> None:
    """Unexpected errors are re-raised under PANIC policy."""

    app = Application()

    provider = app.container.resolve("provider")

    def fail_initialize() -> None:
        raise RuntimeError("simulated panic failure")

    provider.initialize = fail_initialize  # type: ignore[method-assign]

    with pytest.raises(
        RuntimeError,
        match="simulated panic failure",
    ):
        app.start()

    assert app.state == ApplicationState.STARTING
