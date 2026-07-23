"""Drive checks: wheel stalls and loss of traction.

Neither the drive nor the navigation subsystem can detect a jammed caster on
its own. Only the disagreement between them reveals it, so that check lives
here rather than in either subsystem's own reporting.
"""

from __future__ import annotations

from vacuum_service.config import MOVING_WHEEL_RPM, STALLED_SAMPLE_THRESHOLD
from vacuum_service.event_structure import Event
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask
from vacuum_service.text_helpers import count_of


def check_wheel_stalls(session: Session) -> list[ServiceTask]:
    stalls = session.of_type("wheel_stall")
    if not stalls:
        return []
    return [_stall_task(stalls)]


def check_traction(session: Session) -> list[ServiceTask]:
    stalled = _samples_driving_without_progress(session)
    if stalled < STALLED_SAMPLE_THRESHOLD:
        return []
    return [_traction_task(stalled)]


def _samples_driving_without_progress(session: Session) -> int:
    distance = session.series("drive_telemetry", "distance_m")
    wheel_rpm = session.series("drive_telemetry", "left_wheel_rpm")
    pairs = zip(_deltas(distance), wheel_rpm[1:], strict=False)
    return sum(1 for moved, rpm in pairs if rpm > MOVING_WHEEL_RPM and moved <= 0)


def _deltas(values: list[float]) -> list[float]:
    return [later - earlier for earlier, later in zip(values, values[1:], strict=False)]


def _stall_task(stalls: list[Event]) -> ServiceTask:
    wheels = sorted({str(event.payload.get("wheel")) for event in stalls})
    peak = max(float(event.payload.get("motor_current_ma", 0)) for event in stalls)
    return ServiceTask(
        priority=Priority.INSPECT,
        component=f"Drive wheel ({', '.join(wheels)})",
        finding=f"{count_of(len(stalls), 'wheel stall warning')} during the run",
        evidence=f"peak motor current {peak:.0f} mA on the {', '.join(wheels)} wheel",
        action=(
            "Clear debris from the wheel housing and check the wheel turns freely "
            "by hand. Replace the drive module if stalls continue."
        ),
    )


def _traction_task(stalled_samples: int) -> ServiceTask:
    return ServiceTask(
        priority=Priority.INSPECT,
        component="Caster wheel / traction",
        finding="Wheels turned while the robot made no forward progress",
        evidence=(
            f"{count_of(stalled_samples, 'telemetry sample')} show wheel rotation above "
            f"{MOVING_WHEEL_RPM} rpm with no increase in distance_m"
        ),
        action=(
            "Pull the front caster out of its housing and clear hair from the axle. "
        ),
    )
