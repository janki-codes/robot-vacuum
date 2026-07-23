from __future__ import annotations

from vacuum_service.diagnostics import cleaning
from vacuum_service.service_tasks import Priority


def test_rising_sweeper_current_asks_for_an_inspection(make_session, cleaning_telemetry):
    events = cleaning_telemetry("sweeper_ma", [300, 300, 300, 500, 500, 500])

    tasks = cleaning.check_sweeper_load(make_session(events))

    assert tasks[0].priority is Priority.INSPECT
    assert "sweeper" in tasks[0].component.lower()


def test_steady_sweeper_current_needs_no_task(make_session, cleaning_telemetry):
    events = cleaning_telemetry("sweeper_ma", [300] * 6)

    assert cleaning.check_sweeper_load(make_session(events)) == []


def test_too_few_samples_to_judge_a_trend_produces_no_task(
    make_session, cleaning_telemetry
):
    events = cleaning_telemetry("sweeper_ma", [300, 900])

    assert cleaning.check_sweeper_load(make_session(events)) == []


def test_bin_full_is_a_replace_priority_task(make_session, make_event):
    events = [make_event("bin_full", "cleaning", {"fill_estimate_pct": 99})]

    tasks = cleaning.check_bin(make_session(events))

    assert tasks[0].priority is Priority.REPLACE


def test_bin_approaching_capacity_is_monitor_only(make_session, cleaning_telemetry):
    events = cleaning_telemetry("bin_fill_pct", [40, 95])

    tasks = cleaning.check_bin(make_session(events))

    assert tasks[0].priority is Priority.MONITOR


def test_bin_well_below_capacity_needs_no_task(make_session, cleaning_telemetry):
    events = cleaning_telemetry("bin_fill_pct", [10, 40])

    assert cleaning.check_bin(make_session(events)) == []
