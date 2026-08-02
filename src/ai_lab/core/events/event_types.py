"""Enterprise event types."""

from enum import StrEnum


class EventType(StrEnum):
    """Application event types."""

    APPLICATION_STARTED = "ApplicationStarted"
    APPLICATION_STOPPED = "ApplicationStopped"

    CONFIGURATION_LOADED = "ConfigurationLoaded"

    CONTAINER_CREATED = "ContainerCreated"

    PROVIDER_REGISTERED = "ProviderRegistered"

    PLUGIN_LOADED = "PluginLoaded"

    MCP_CONNECTED = "MCPConnected"

    WORKFLOW_STARTED = "WorkflowStarted"
    WORKFLOW_FINISHED = "WorkflowFinished"

    ERROR_OCCURRED = "ErrorOccurred"
