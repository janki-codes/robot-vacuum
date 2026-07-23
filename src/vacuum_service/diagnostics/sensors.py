"""Sensor plausibility checks: readings no working sensor could produce."""

from __future__ import annotations

from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask
from vacuum_service.text_helpers import count_of


def check_impossible_readings(session: Session) -> list[ServiceTask]:
    readings = session.findings_with_code("VALUE_OUT_OF_RANGE")
    if not readings:
        return []
    return [_impossible_reading_task(readings)]


def _impossible_reading_task(readings: list) -> ServiceTask:
    lines = ", ".join(str(reading.line_number) for reading in readings[:5])
    return ServiceTask(
        priority=Priority.INSPECT,
        component="Sensors",
        finding=(
            f"{count_of(len(readings), 'reading')} fell outside physically "
            f"possible ranges"
        ),
        evidence=f"see log lines {lines}",
        action=(
            "A sensor reporting an impossible value is faulty or miscalibrated. "
            "Identify the reporting subsystem from the log line and test that "
            "sensor directly."
        ),
    )
