from __future__ import annotations

from vacuum_service.diagnostics import navigation
from vacuum_service.service_tasks import Priority


def test_lost_localisation_asks_the_technician_to_check_the_camera(
    make_session, make_event
):
    events = [make_event("localization_lost", "navigation", {"last_known_zone": "hall"})]

    tasks = navigation.check_localisation(make_session(events))

    assert "camera" in tasks[0].component.lower()


def test_persistently_low_confidence_is_flagged_without_a_loss_event(
    make_session, make_event
):
    events = [
        make_event(
            "navigation_telemetry",
            "navigation",
            {"localization_confidence": 0.2},
            seq=index,
        )
        for index in range(1, 4)
    ]

    assert navigation.check_localisation(make_session(events)) != []


def test_healthy_confidence_needs_no_task(make_session, make_event):
    events = [
        make_event(
            "navigation_telemetry",
            "navigation",
            {"localization_confidence": 0.95},
            seq=index,
        )
        for index in range(1, 4)
    ]

    assert navigation.check_localisation(make_session(events)) == []


def test_cliff_fault_is_a_replace_priority_task(make_session, make_event):
    events = [make_event("cliff_fault", "navigation", {"sensor": "fl"})]

    tasks = navigation.check_cliff_sensors(make_session(events))

    assert tasks[0].priority is Priority.REPLACE
