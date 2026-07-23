"""Return home checks: did the robot reach its dock and finish?"""

from __future__ import annotations

from vacuum_service.config import COMPLETED_STATES
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask


def check_returns_home(session: Session) -> list[ServiceTask]:
    if session.final_state in COMPLETED_STATES:
        return []
    return [_incomplete_task(session)]


def _incomplete_task(session: Session) -> ServiceTask:
    return ServiceTask(
        priority=Priority.INSPECT,
        component="Run outcome",
        finding=f"Run did not finish cleanly: ended in state '{session.final_state}'",
        evidence=_ending_evidence(session),
        action=(
            "Work through the higher-priority tasks above, then run a full test "
            "cycle and confirm the robot reaches its dock."
        ),
    )


def _ending_evidence(session: Session) -> str:
    if session.reached_dock:
        return f"robot docked but the log ends in '{session.final_state}'"
    return "robot never reached its dock"
