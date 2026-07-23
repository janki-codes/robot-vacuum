from __future__ import annotations

from vacuum_service.diagnostics import power
from vacuum_service.service_tasks import Priority


def test_battery_temperature_warning_asks_for_an_inspection(make_session, make_event):
    events = [make_event("battery_temp_warning", "charging", {"temp_c": 61.0})]

    tasks = power.check_battery_temperature(make_session(events))

    assert tasks[0].priority is Priority.INSPECT


def test_no_temperature_warning_needs_no_task(make_session):
    assert power.check_battery_temperature(make_session()) == []


def test_battery_low_after_a_small_draw_asks_for_a_replacement(make_session, make_event):
    events = [
        make_event("battery_low", "charging", {"level_pct": 78}, seq=1),
        make_event("charging_telemetry", "charging", {"level_pct": 100}, seq=2),
        make_event("charging_telemetry", "charging", {"level_pct": 78}, seq=3),
    ]

    tasks = power.check_battery_endurance(make_session(events))

    assert tasks[0].priority is Priority.REPLACE


def test_battery_low_after_a_full_run_needs_no_task(make_session, make_event):
    events = [
        make_event("battery_low", "charging", {"level_pct": 15}, seq=1),
        make_event("charging_telemetry", "charging", {"level_pct": 100}, seq=2),
        make_event("charging_telemetry", "charging", {"level_pct": 15}, seq=3),
    ]

    assert power.check_battery_endurance(make_session(events)) == []
