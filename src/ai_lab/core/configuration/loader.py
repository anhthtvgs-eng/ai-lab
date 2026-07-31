"""Configuration loader."""

import tomllib
from pathlib import Path

from ai_lab.core.configuration.models import SettingsModel

CONFIG_FILE = Path("configs/settings.toml")


def load_settings() -> SettingsModel:
    """Load application settings from TOML."""

    with CONFIG_FILE.open("rb") as file:
        data = tomllib.load(file)

    return SettingsModel.model_validate(data)
