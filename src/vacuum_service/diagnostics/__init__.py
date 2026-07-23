"""The diagnostic check registry."""

from __future__ import annotations

from collections.abc import Callable

from vacuum_service.diagnostics import (
    cleaning,
    connectivity,
    docking,
    drive,
    navigation,
    power,
    returns_home,
    sensors,
)
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import ServiceTask, prioritise

Check = Callable[[Session], list[ServiceTask]]

ALL_CHECKS: tuple[Check, ...] = (
    cleaning.check_bin,
    cleaning.check_sweeper_load,
    connectivity.check_connectivity,
    docking.check_docking,
    drive.check_traction,
    drive.check_wheel_stalls,
    navigation.check_cliff_sensors,
    navigation.check_localisation,
    returns_home.check_returns_home,
    power.check_battery_endurance,
    power.check_battery_temperature,
    sensors.check_impossible_readings,
)


def diagnose(
    session: Session, checks: tuple[Check, ...] = ALL_CHECKS
) -> list[ServiceTask]:
    """Run every check against one session, returning tasks highest priority first."""
    return prioritise([task for check in checks for task in check(session)])
