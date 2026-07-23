"""Session splitting: one log file into its cleaning sessions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from vacuum_service.event_structure import Event
from vacuum_service.log_quality.finding import Anomaly
from vacuum_service.log_quality.replay import replay
from vacuum_service.log_quality.validator import check


@dataclass(frozen=True)
class Session:
    """One cleaning session: its events, its outcome, and how it went wrong."""

    session_id: str
    events: list[Event]
    final_state: str
    sequence_findings: list[Anomaly]
    validity_findings: list[Anomaly]

    def of_type(self, event_type: str) -> list[Event]:
        return [event for event in self.events if event.event_type == event_type]

    def telemetry(self, event_type: str) -> list[dict[str, Any]]:
        return [event.payload for event in self.of_type(event_type)]

    def series(self, event_type: str, field: str) -> list[float]:
        values = (payload.get(field) for payload in self.telemetry(event_type))
        return [value for value in values if isinstance(value, int | float)]

    def findings_with_code(self, code: str) -> list[Anomaly]:
        every = self.validity_findings + self.sequence_findings
        return [finding for finding in every if finding.code == code]

    @property
    def reached_dock(self) -> bool:
        return bool(self.of_type("dock_contact"))

    @property
    def short_id(self) -> str:
        return self.session_id[:8]


def split(events: list[Event]) -> list[Session]:
    """Group events by session_id, keeping the order the sessions first appear."""
    return [_build(identifier, group) for identifier, group in _grouped(events).items()]


def _grouped(events: list[Event]) -> dict[str, list[Event]]:
    grouped: dict[str, list[Event]] = {}
    for event in events:
        grouped.setdefault(str(event.session_id), []).append(event)
    return grouped


def _build(session_id: str, events: list[Event]) -> Session:
    walked = replay(events)
    return Session(
        session_id=session_id,
        events=events,
        final_state=walked.state,
        sequence_findings=walked.anomalies,
        validity_findings=[finding for event in events for finding in check(event)],
    )
