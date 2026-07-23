"""The Event record: the shape every log line takes once read."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Event:
    """An event: a meaningful activity on the robot, or regular telemetry output."""

    line_number: int
    event_id: str
    timestamp: str
    session_id: str
    seq: int
    source: str
    event_type: str
    severity: str
    schema_version: str
    payload: dict[str, Any]

    @property
    def is_telemetry(self) -> bool:
        return self.event_type.endswith("_telemetry")
