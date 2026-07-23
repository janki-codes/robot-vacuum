"""A Session builder, so diagnostic tests never touch a file."""

from __future__ import annotations

import pytest

from vacuum_service.event_structure import Event
from vacuum_service.log_quality import Session

SESSION_ID = "11111111-2222-3333-4444-555555555555"


@pytest.fixture
def make_session():
    def build(events: list[Event] | None = None, **overrides) -> Session:
        defaults = {
            "session_id": SESSION_ID,
            "events": events or [],
            "final_state": "idle",
            "sequence_findings": [],
            "validity_findings": [],
        }
        return Session(**{**defaults, **overrides})

    return build


@pytest.fixture
def cleaning_telemetry(make_event):
    def build(field: str, values: list[float]) -> list[Event]:
        return [
            make_event("cleaning_telemetry", "cleaning", {field: value}, seq=index)
            for index, value in enumerate(values, 1)
        ]

    return build
