from __future__ import annotations

from vacuum_service.log_quality.validator import check


def test_conforming_event_has_no_anomalies(make_event):
    event = make_event("battery_low", "charging", {"level_pct": 15})

    assert check(event) == []


def test_unknown_event_type_is_reported_once(make_event):
    event = make_event("carpet_boost_engaged", "navigation", {"surface": "carpet"})

    codes = [anomaly.code for anomaly in check(event)]

    assert codes == ["UNKNOWN_EVENT_TYPE"]


def test_source_that_disagrees_with_the_model_is_reported(make_event):
    event = make_event("battery_low", "drive", {"level_pct": 15})

    codes = [anomaly.code for anomaly in check(event)]

    assert "SOURCE_MISMATCH" in codes


def test_missing_payload_field_is_reported(make_event):
    event = make_event("battery_low", "charging", {})

    codes = [anomaly.code for anomaly in check(event)]

    assert "PAYLOAD_MISMATCH" in codes


def test_unexpected_payload_field_is_reported(make_event):
    event = make_event("battery_low", "charging", {"level_pct": 15, "extra": 1})

    codes = [anomaly.code for anomaly in check(event)]

    assert "PAYLOAD_MISMATCH" in codes


def test_value_beyond_its_physical_range_is_reported(make_event):
    event = make_event("battery_low", "charging", {"level_pct": 140})

    anomalies = check(event)

    assert anomalies[0].code == "VALUE_OUT_OF_RANGE"
    assert "140" in anomalies[0].detail


def test_boundary_value_is_accepted(make_event):
    event = make_event("battery_low", "charging", {"level_pct": 100})

    assert check(event) == []


def test_boolean_is_not_treated_as_a_number(make_event):
    event = make_event(
        "docking_telemetry", "docking", {"beacon_visible": True, "beacon_strength": 60}
    )

    assert check(event) == []
