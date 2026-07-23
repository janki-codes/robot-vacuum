"""Connectivity checks: signal strength and dropouts."""

from __future__ import annotations

from vacuum_service.config import WEAK_SIGNAL_DBM
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask
from vacuum_service.text_helpers import count_of


def check_connectivity(session: Session) -> list[ServiceTask]:
    if not session.of_type("connection_lost"):
        return []
    return [_dropout_task(session)]


def _dropout_task(session: Session) -> ServiceTask:
    dropouts = len(session.of_type("connection_lost"))
    return ServiceTask(
        priority=_dropout_priority(session),
        component="Wi-Fi",
        finding="Robot lost its network connection during the run",
        evidence=_dropout_evidence(session, dropouts),
        action=(
            "Check Wi-Fi coverage in the zones the robot was cleaning when the "
            "connection dropped. Events buffered on the robot are overwritten "
            "during long outages, so gaps in this log are expected, not faults."
        ),
    )


def _dropout_priority(session: Session) -> Priority:
    if _weakest_signal(session) is None:
        return Priority.MONITOR
    return Priority.INSPECT


def _dropout_evidence(session: Session, dropouts: int) -> str:
    weakest = _weakest_signal(session)
    if weakest is None:
        return count_of(dropouts, "connection_lost event")
    return (
        f"{count_of(dropouts, 'connection_lost event')}, "
        f"signal fell to {weakest:.0f} dBm"
    )


def _weakest_signal(session: Session) -> float | None:
    signal = session.series("connectivity_telemetry", "rssi_dbm")
    if not signal or min(signal) > WEAK_SIGNAL_DBM:
        return None
    return min(signal)
