"""State machine replay: finding impossible event sequences."""

from __future__ import annotations

from dataclasses import dataclass, field

from vacuum_service.event_structure import Event
from vacuum_service.log_quality.finding import Anomaly
from vacuum_service.log_quality.spec import (
    EVENT_SPECS,
    INITIAL_STATE,
    TRANSITION_EVENTS,
    TRANSITIONS,
)


@dataclass
class Replay:
    """The state machine walked forward over one log."""

    state: str = INITIAL_STATE
    anomalies: list[Anomaly] = field(default_factory=list)
    _previous_seq: int | None = None

    def apply(self, event: Event) -> None:
        self._check_sequence(event)
        self._check_reported_state(event)
        self._advance(event)

    def _check_sequence(self, event: Event) -> None:
        if self._previous_seq is not None:
            self.anomalies.extend(_sequence_issues(event, self._previous_seq))
        self._previous_seq = event.seq

    def _check_reported_state(self, event: Event) -> None:
        if event.event_type != "controller_telemetry":
            return
        self.anomalies.extend(_state_disagreement(event, self.state))

    def _advance(self, event: Event) -> None:
        if event.event_type not in TRANSITION_EVENTS:
            return
        destination = TRANSITIONS.get((self.state, event.event_type))
        if destination is None:
            self.anomalies.append(_illegal_transition(event, self.state))
            return
        self.state = destination


def replay(events: list[Event]) -> Replay:
    """Walk the log in order, recording every sequence-level problem."""
    session = Replay()
    for event in _known(events):
        session.apply(event)
    return session


def _known(events: list[Event]) -> list[Event]:
    return [event for event in events if event.event_type in EVENT_SPECS]


def _sequence_issues(event: Event, previous_seq: int) -> list[Anomaly]:
    if event.seq == previous_seq + 1:
        return []
    if event.seq <= previous_seq:
        return [_seq_not_increasing(event, previous_seq)]
    return [_seq_gap(event, previous_seq)]


def _seq_not_increasing(event: Event, previous_seq: int) -> Anomaly:
    return Anomaly(
        "SEQ_NOT_INCREASING",
        event.line_number,
        f"seq {event.seq} follows seq {previous_seq}. Sequence numbers must "
        f"increase; a repeat means the same event was recorded twice.",
    )


def _seq_gap(event: Event, previous_seq: int) -> Anomaly:
    missing = event.seq - previous_seq - 1
    return Anomaly(
        "SEQ_GAP",
        event.line_number,
        f"{missing} events missing between seq {previous_seq} and {event.seq}. "
        f"Expect this after a connection loss, when the on-robot buffer wrapped.",
    )


def _state_disagreement(event: Event, derived_state: str) -> list[Anomaly]:
    reported = event.payload.get("state")
    if reported == derived_state:
        return []
    return [
        Anomaly(
            "STATE_DISAGREEMENT",
            event.line_number,
            f"controller reports state '{reported}' but the log's transitions give "
            f"'{derived_state}'. One of the two is wrong.",
        )
    ]


def _illegal_transition(event: Event, state: str) -> Anomaly:
    return Anomaly(
        "ILLEGAL_TRANSITION",
        event.line_number,
        f"'{event.event_type}' cannot occur in state '{state}'. Either an earlier "
        f"event is missing, or the robot reported an event it could not have "
        f"produced.",
    )
