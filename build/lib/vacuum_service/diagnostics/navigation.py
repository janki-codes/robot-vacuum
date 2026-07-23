"""Navigation checks: localisation quality and cliff sensors."""

from __future__ import annotations

from statistics import mean

from vacuum_service.config import LOW_CONFIDENCE
from vacuum_service.log_quality import Session
from vacuum_service.service_tasks import Priority, ServiceTask
from vacuum_service.text_helpers import count_of


def check_localisation(session: Session) -> list[ServiceTask]:
    losses = session.of_type("localization_lost")
    confidence = session.series("navigation_telemetry", "localization_confidence")
    if not losses and not _is_persistently_low(confidence):
        return []
    return [_localisation_task(len(losses), confidence)]


def check_cliff_sensors(session: Session) -> list[ServiceTask]:
    if not session.of_type("cliff_fault"):
        return []
    return [_cliff_fault_task(session)]


def _is_persistently_low(confidence: list[float]) -> bool:
    return bool(confidence) and mean(confidence) < LOW_CONFIDENCE


def _localisation_task(losses: int, confidence: list[float]) -> ServiceTask:
    average = mean(confidence) if confidence else 0.0
    return ServiceTask(
        priority=Priority.INSPECT,
        component="Navigation camera",
        finding="Robot lost its position fix during the run",
        evidence=(
            f"{count_of(losses, 'localization_lost event')}, "
            f"mean localization_confidence {average:.2f}"
        ),
        action=(
            "Wipe the upward-facing camera window. If it is clean, check room "
            "lighting: this model navigates by camera and loses its fix in the dark."
        ),
    )


def _cliff_fault_task(session: Session) -> ServiceTask:
    sensors = sorted(
        {str(event.payload.get("sensor")) for event in session.of_type("cliff_fault")}
    )
    return ServiceTask(
        priority=Priority.REPLACE,
        component=f"Cliff sensor ({', '.join(sensors)})",
        finding="Cliff sensor fault ended the run",
        evidence=f"cliff_fault reported on sensor {', '.join(sensors)}",
        action=(
            "Wipe all four cliff sensor windows with a dry cloth. Replace the "
            "sensor if the fault repeats on a clean, well-lit floor."
        ),
    )
