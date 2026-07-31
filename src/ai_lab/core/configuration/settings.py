"""Global application settings."""

from ai_lab.core.configuration.loader import load_settings
from ai_lab.core.configuration.models import SettingsModel

settings: SettingsModel = load_settings()
