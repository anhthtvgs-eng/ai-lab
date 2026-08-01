"""Enterprise error result."""

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class ErrorResult:
    """Unified application error result."""

    error_type: str
    error_code: str
    message: str
    details: dict[str, Any]
