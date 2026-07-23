from __future__ import annotations

from vacuum_service.diagnostics import docking
from vacuum_service.service_tasks import Priority


def test_failed_docking_is_a_replace_priority_task(make_session, make_event):
    events = [make_event("dock_not_found", "docking", {"attempts": 3, "duration_s": 90})]

    tasks = docking.check_docking(make_session(events))

    assert tasks[0].priority is Priority.REPLACE


def test_docking_on_the_first_attempt_needs_no_task(make_session, make_event):
    events = [make_event("dock_contact", "docking", {"attempts": 1})]

    assert docking.check_docking(make_session(events)) == []


def test_docking_after_retries_is_monitor_only(make_session, make_event):
    events = [make_event("dock_contact", "docking", {"attempts": 3})]

    tasks = docking.check_docking(make_session(events))

    assert tasks[0].priority is Priority.MONITOR
