"""Enterprise logging handlers."""

from logging.handlers import RotatingFileHandler
from pathlib import Path

from ai_lab.core.logging.formatter import EnterpriseFormatter

LOG_DIRECTORY = Path("logs")
LOG_FILE = LOG_DIRECTORY / "ai-lab.log"


class EnterpriseFileHandler(RotatingFileHandler):
    """Enterprise rotating file handler."""

    def __init__(self) -> None:
        LOG_DIRECTORY.mkdir(
            exist_ok=True,
        )

        super().__init__(
            filename=LOG_FILE,
            maxBytes=10 * 1024 * 1024,
            backupCount=5,
            encoding="utf-8",
        )

        self.setFormatter(
            EnterpriseFormatter(),
        )
