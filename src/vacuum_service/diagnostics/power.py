"""Power checks: battery temperature and endurance."""

from __future__ import annotations

from vacuum_service.config import SHORT_RUN_DRAIN_PCT
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask
from vacuum_service.text_helpers import count_of


def check_battery_temperature(session: Session) -> list[ServiceTask]:
    warnings = session.of_type("battery_temp_warning")
    if not warnings:
        return []
    peak = max(float(event.payload.get("temp_c", 0)) for event in warnings)
    return [_temperature_task(len(warnings), peak)]


def check_battery_endurance(session: Session) -> list[ServiceTask]:
    if not session.of_type("battery_low"):
        return []
    drained = _drain(session)
    if drained is None or drained >= SHORT_RUN_DRAIN_PCT:
        return []
    return [_endurance_task(drained)]


def _drain(session: Session) -> float | None:
    levels = session.series("charging_telemetry", "level_pct")
    if not levels:
        return None
    return max(levels) - min(levels)


def _temperature_task(count: int, peak: float) -> ServiceTask:
    return ServiceTask(
        priority=Priority.INSPECT,
        component="Battery",
        finding="Battery temperature left its normal band",
        evidence=f"{count_of(count, 'battery_temp_warning event')}, peak {peak:.1f} C",
        action=(
            "Check the battery bay for trapped debris blocking airflow, and confirm "
            "the robot is not docked in direct sunlight. Replace the battery if "
            "warnings continue at normal room temperature."
        ),
    )


def _endurance_task(drained: float) -> ServiceTask:
    return ServiceTask(
        priority=Priority.REPLACE,
        component="Battery",
        finding="Battery reached low charge after an unusually short run",
        evidence=f"battery_low reported after only {drained:.0f}% was drawn",
        action=(
            "Run a full charge cycle and repeat the test. A battery that reports "
            "low after drawing less than "
            f"{SHORT_RUN_DRAIN_PCT}% has lost capacity and should be replaced."
        ),
    )
