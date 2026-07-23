"""The loader, validator and replay working together over a whole file."""

from __future__ import annotations

from vacuum_service.log_quality import analyse


def _codes(analysis) -> set[str]:
    findings = analysis.validity_findings + analysis.sequence_findings
    return {finding.code for finding in findings}


def test_clean_log_produces_no_anomalies(write_log, envelope):
    path = write_log(
        [
            envelope("post_passed", "controller", 1),
            envelope("start_clean_signal_received", "controller", 2, origin="button"),
            envelope(
                "coverage_complete", "navigation", 3, coverage_pct=100, area_sqm=40.0
            ),
            envelope("dock_contact", "docking", 4, attempts=1),
            envelope("charge_complete", "charging", 5, level_pct=100),
        ]
    )

    analysis = analyse(path)

    assert analysis.validity_findings == []
    assert analysis.sequence_findings == []
    assert analysis.sessions[0].final_state == "idle"


def test_malformed_line_does_not_stop_later_events_being_read(write_log, envelope):
    path = write_log(
        [
            envelope("post_passed", "controller", 1),
            '{"truncated":',
            envelope("start_clean_signal_received", "controller", 2, origin="button"),
        ]
    )

    analysis = analyse(path)

    assert len(analysis.malformed) == 1
    assert analysis.sessions[0].final_state == "cleaning"


def test_schema_and_sequence_problems_are_collected_together(write_log, envelope):
    path = write_log(
        [
            envelope("post_passed", "controller", 1),
            envelope("battery_low", "charging", 2, level_pct=140),
            envelope("dock_contact", "docking", 9, attempts=1),
        ]
    )

    expected = {"VALUE_OUT_OF_RANGE", "SEQ_GAP", "ILLEGAL_TRANSITION"}

    assert expected <= _codes(analyse(path))


def test_line_numbers_survive_the_whole_pipeline(write_log, envelope):
    path = write_log(
        [
            envelope("post_passed", "controller", 1),
            envelope("battery_low", "charging", 2, level_pct=140),
        ]
    )

    analysis = analyse(path)
    out_of_range = [
        f for f in analysis.validity_findings if f.code == "VALUE_OUT_OF_RANGE"
    ]

    assert out_of_range[0].line_number == 2


def test_unknown_event_type_is_reported_but_replay_continues(write_log, envelope):
    path = write_log(
        [
            envelope("post_passed", "controller", 1),
            envelope("carpet_boost_engaged", "navigation", 2, surface="carpet"),
            envelope("start_clean_signal_received", "controller", 3, origin="app"),
        ]
    )

    analysis = analyse(path)

    assert "UNKNOWN_EVENT_TYPE" in _codes(analysis)
    assert analysis.sessions[0].final_state == "cleaning"


def test_events_are_split_into_one_session_per_session_id(write_log, envelope):
    first = envelope("post_passed", "controller", 1)
    second = envelope("post_passed", "controller", 1)
    second["session_id"] = "99999999-8888-7777-6666-555555555555"

    analysis = analyse(write_log([first, second]))

    assert len(analysis.sessions) == 2


def test_each_session_keeps_its_own_outcome(write_log, envelope):
    finished = envelope("post_passed", "controller", 1)
    failed = envelope("post_failed", "controller", 1, failed_subsystem="drive")
    failed["session_id"] = "99999999-8888-7777-6666-555555555555"

    analysis = analyse(write_log([finished, failed]))

    assert [session.final_state for session in analysis.sessions] == ["idle", "fault"]


def test_sequence_numbers_restart_per_session_without_a_gap(write_log, envelope):
    first = envelope("post_passed", "controller", 1)
    second = envelope("post_passed", "controller", 1)
    second["session_id"] = "99999999-8888-7777-6666-555555555555"

    analysis = analyse(write_log([first, second]))

    assert analysis.sequence_findings == []
