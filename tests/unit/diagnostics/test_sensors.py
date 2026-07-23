from __future__ import annotations

from vacuum_service.diagnostics import sensors
from vacuum_service.log_quality import Anomaly
from vacuum_service.service_tasks import Priority


def test_impossible_reading_asks_for_a_sensor_test(make_session):
    findings = [Anomaly("VALUE_OUT_OF_RANGE", 44, "level_pct is 140")]

    tasks = sensors.check_impossible_readings(make_session(validity_findings=findings))

    assert tasks[0].priority is Priority.INSPECT
    assert "44" in tasks[0].evidence


def test_readings_within_range_need_no_task(make_session):
    assert sensors.check_impossible_readings(make_session()) == []
