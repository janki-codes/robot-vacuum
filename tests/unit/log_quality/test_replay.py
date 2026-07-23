from __future__ import annotations

from vacuum_service.log_quality.replay import replay


def _codes(session) -> list[str]:
    return [anomaly.code for anomaly in session.anomalies]


def test_happy_path_reaches_idle(make_event):
    events = [
        make_event("post_passed", "controller", seq=1),
        make_event("start_clean_signal_received", "controller", {"origin": "button"}, 2),
        make_event("coverage_complete", "navigation", {"coverage_pct": 100}, 3),
        make_event("dock_contact", "docking", {"attempts": 1}, 4),
        make_event("charge_complete", "charging", {"level_pct": 100}, 5),
    ]

    session = replay(events)

    assert session.state == "idle"
    assert session.anomalies == []


def test_event_impossible_in_the_current_state_is_reported(make_event):
    events = [
        make_event("post_passed", "controller", seq=1),
        make_event("dock_contact", "docking", {"attempts": 1}, 2),
    ]

    assert "ILLEGAL_TRANSITION" in _codes(replay(events))


def test_observational_events_are_legal_in_any_state(make_event):
    events = [
        make_event("post_passed", "controller", seq=1),
        make_event("led", "user_interaction", {"led_state": "running"}, 2),
    ]

    assert replay(events).anomalies == []


def test_gap_in_sequence_numbers_is_reported(make_event):
    events = [
        make_event("post_passed", "controller", seq=1),
        make_event("led", "user_interaction", {"led_state": "off"}, 9),
    ]

    assert "SEQ_GAP" in _codes(replay(events))


def test_repeated_sequence_number_is_reported(make_event):
    events = [
        make_event("post_passed", "controller", seq=1),
        make_event("led", "user_interaction", {"led_state": "off"}, 1),
    ]

    assert "SEQ_NOT_INCREASING" in _codes(replay(events))


def test_controller_reporting_a_different_state_is_reported(make_event):
    events = [
        make_event("post_passed", "controller", seq=1),
        make_event("controller_telemetry", "controller", {"state": "cleaning"}, 2),
    ]

    assert "STATE_DISAGREEMENT" in _codes(replay(events))


def test_unknown_event_types_do_not_break_the_replay(make_event):
    events = [
        make_event("post_passed", "controller", seq=1),
        make_event("carpet_boost_engaged", "navigation", seq=2),
        make_event("start_clean_signal_received", "controller", {"origin": "app"}, 3),
    ]

    assert replay(events).state == "cleaning"
