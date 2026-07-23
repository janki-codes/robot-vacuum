from __future__ import annotations

from vacuum_service.diagnostics import connectivity
from vacuum_service.service_tasks import Priority


def test_connection_loss_is_reported_with_the_weakest_signal(make_session, make_event):
    events = [
        make_event("connection_lost", "connectivity", seq=1),
        make_event("connectivity_telemetry", "connectivity", {"rssi_dbm": -88}, seq=2),
    ]

    tasks = connectivity.check_connectivity(make_session(events))

    assert "-88" in tasks[0].evidence


def test_dropout_on_a_strong_signal_is_monitor_only(make_session, make_event):
    events = [
        make_event("connection_lost", "connectivity", seq=1),
        make_event("connectivity_telemetry", "connectivity", {"rssi_dbm": -45}, seq=2),
    ]

    tasks = connectivity.check_connectivity(make_session(events))

    assert tasks[0].priority is Priority.MONITOR


def test_no_dropout_needs_no_task(make_session):
    assert connectivity.check_connectivity(make_session()) == []
