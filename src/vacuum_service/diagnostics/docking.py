"""Docking checks: finding and reaching the Home Base."""

from __future__ import annotations

from vacuum_service.config import RETRY_WARNING_THRESHOLD
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask


def check_docking(session: Session) -> list[ServiceTask]:
    failures = session.of_type("dock_not_found")
    if failures:
        return [_dock_failure_task(failures[0].payload)]
    return _retry_tasks(session)


def _retry_tasks(session: Session) -> list[ServiceTask]:
    contacts = session.of_type("dock_contact")
    if not contacts:
        return []
    attempts = int(contacts[0].payload.get("attempts", 1))
    if attempts < RETRY_WARNING_THRESHOLD:
        return []
    return [_dock_retry_task(attempts)]


def _dock_failure_task(payload: dict) -> ServiceTask:
    return ServiceTask(
        priority=Priority.REPLACE,
        component="Docking / Home Base",
        finding="Robot could not find its Home Base and ended in a fault",
        evidence=(
            f"dock_not_found after {payload.get('attempts')} attempts over "
            f"{payload.get('duration_s')} seconds"
        ),
        action=(
            "Confirm the Home Base is powered and has clear space around it: "
            "0.5 m either side and 1.2 m in front. Wipe the IR receiver window on "
            "the robot and the beacon window on the base, then retest docking."
        ),
    )


def _dock_retry_task(attempts: int) -> ServiceTask:
    return ServiceTask(
        priority=Priority.MONITOR,
        component="Docking / Home Base",
        finding="Robot needed more than one attempt to dock",
        evidence=f"dock_contact succeeded on attempt {attempts}",
        action=(
            "Check for clutter near the Home Base and wipe the IR windows. "
            "Rising attempt counts usually precede a docking failure."
        ),
    )
