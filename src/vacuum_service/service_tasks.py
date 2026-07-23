"""Service tasks."""

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum


class Priority(IntEnum):
    """Lower value sorts first."""

    REPLACE = 1
    INSPECT = 2
    MONITOR = 3

    @property
    def label(self) -> str:
        return {
            Priority.REPLACE: "P1 REPLACE/REPAIR",
            Priority.INSPECT: "P2 INSPECT",
            Priority.MONITOR: "P3 MONITOR",
        }[self]


@dataclass(frozen=True)
class ServiceTask:
    """One action for a technician, with the evidence behind it."""

    priority: Priority
    component: str
    finding: str
    evidence: str
    action: str


def prioritise(tasks: list[ServiceTask]) -> list[ServiceTask]:
    return sorted(tasks, key=lambda task: (task.priority, task.component))
