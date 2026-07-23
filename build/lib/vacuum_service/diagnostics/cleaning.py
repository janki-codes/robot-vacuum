"""Cleaning head checks: sweeper load and bin capacity."""

from __future__ import annotations

from statistics import mean

from vacuum_service.config import (
    BIN_FILL_WARNING_PCT,
    SWEEPER_RISE_FRACTION,
    SWEEPER_TREND_WINDOW,
)
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask


def check_sweeper_load(session: Session) -> list[ServiceTask]:
    current = session.series("cleaning_telemetry", "sweeper_ma")
    rise = _relative_rise(current)
    if rise is None or rise < SWEEPER_RISE_FRACTION:
        return []
    return [_sweeper_task(current, rise)]


def check_bin(session: Session) -> list[ServiceTask]:
    if session.of_type("bin_full"):
        return [_bin_full_task(session)]
    fill = session.series("cleaning_telemetry", "bin_fill_pct")
    if not fill or max(fill) < BIN_FILL_WARNING_PCT:
        return []
    return [_bin_nearly_full_task(max(fill))]


def _relative_rise(values: list[float]) -> float | None:
    if len(values) < SWEEPER_TREND_WINDOW * 2:
        return None
    start = mean(values[:SWEEPER_TREND_WINDOW])
    end = mean(values[-SWEEPER_TREND_WINDOW:])
    if start == 0:
        return None
    return (end - start) / start


def _sweeper_task(current: list[float], rise: float) -> ServiceTask:
    start = mean(current[:SWEEPER_TREND_WINDOW])
    end = mean(current[-SWEEPER_TREND_WINDOW:])
    return ServiceTask(
        priority=Priority.INSPECT,
        component="Main sweeper",
        finding="Motor current climbed steadily through the run",
        evidence=(
            f"sweeper_ma rose from about {start:.0f} mA to {end:.0f} mA, "
            f"a {rise:.0%} increase"
        ),
        action=(
            "Remove the sweeper and clear hair from the bearings and end caps. "
            "Replace the sweeper if the current stays high after cleaning."
        ),
    )


def _bin_full_task(session: Session) -> ServiceTask:
    reported = session.of_type("bin_full")[0].payload.get("fill_estimate_pct")
    return ServiceTask(
        priority=Priority.REPLACE,
        component="Dust bin",
        finding="Bin reached capacity and ended the run early",
        evidence=f"bin_full reported at {reported}% fill",
        action=(
            "Empty the bin and wipe the inner and outer full-bin sensor ports. "
            "A bin reported full while visibly empty means dirty sensor ports."
        ),
    )


def _bin_nearly_full_task(peak: float) -> ServiceTask:
    return ServiceTask(
        priority=Priority.MONITOR,
        component="Dust bin",
        finding="Bin approached capacity before the run ended",
        evidence=f"bin_fill_pct peaked at {peak:.0f}%",
        action="Empty the bin before the next run to avoid a mid-run stop.",
    )
