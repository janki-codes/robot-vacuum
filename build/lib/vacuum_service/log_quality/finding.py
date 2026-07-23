"""Log quality findings: what a check produces when a log is wrong."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MalformedLine:
    """A line that could not be read as an event."""

    line_number: int
    reason: str
    raw: str


@dataclass(frozen=True)
class Anomaly:
    """Something wrong with the log itself, rather than with the robot."""

    code: str
    line_number: int
    detail: str
