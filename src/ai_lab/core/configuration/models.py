"""Configuration models for AI-Lab."""

from pydantic import BaseModel


class ApplicationConfig(BaseModel):
    """Application configuration."""

    name: str
    version: str
    environment: str


class LoggingConfig(BaseModel):
    """Logging configuration."""

    level: str


class AIConfig(BaseModel):
    """AI provider configuration."""

    default_provider: str


class StorageConfig(BaseModel):
    """Storage configuration."""

    workspace: str


class MCPConfig(BaseModel):
    """MCP configuration."""

    enabled: bool


class PluginsConfig(BaseModel):
    """Plugin configuration."""

    enabled: bool


class WorkflowConfig(BaseModel):
    """Workflow configuration."""

    enabled: bool


class TelemetryConfig(BaseModel):
    """Telemetry configuration."""

    enabled: bool


class SettingsModel(BaseModel):
    """Complete application settings."""

    application: ApplicationConfig
    logging: LoggingConfig
    ai: AIConfig
    storage: StorageConfig
    mcp: MCPConfig
    plugins: PluginsConfig
    workflow: WorkflowConfig
    telemetry: TelemetryConfig
