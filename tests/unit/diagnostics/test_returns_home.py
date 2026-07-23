from __future__ import annotations

from vacuum_service.diagnostics import returns_home
from vacuum_service.service_tasks import Priority


def test_session_ending_in_fault_is_reported_as_incomplete(make_session):
    tasks = returns_home.check_returns_home(make_session(final_state="fault"))

    assert tasks[0].priority is Priority.INSPECT


def test_session_ending_in_idle_needs_no_task(make_session):
    assert returns_home.check_returns_home(make_session(final_state="idle")) == []


def test_evidence_says_whether_the_robot_reached_its_dock(make_session, make_event):
    events = [make_event("dock_contact", "docking", {"attempts": 1})]

    tasks = returns_home.check_returns_home(make_session(events, final_state="fault"))

    assert "docked" in tasks[0].evidence
