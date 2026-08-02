"""Enterprise base event."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import uuid4

from ai_lab.core.events.event_types import EventType


@dataclass(slots=True)
class BaseEvent:
    """Base class for all application events."""

    event_type: EventType
    payload: dict[str, Any] = field(default_factory=dict)
    event_id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=datetime.now)

    def metadata(self) -> dict[str, Any]:
        """Return event metadata."""

        return {
            "event_id": self.event_id,
            "event_type": self.event_type.value,
            "timestamp": self.timestamp.isoformat(),
        }

    def to_dict(self) -> dict[str, Any]:
        """Return the complete event as a dictionary."""

        return {
            **self.metadata(),
            "payload": self.payload,
        }
