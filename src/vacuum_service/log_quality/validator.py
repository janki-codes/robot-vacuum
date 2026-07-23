"""Event validation: one event against the event model."""

from __future__ import annotations

from vacuum_service.config import PLAUSIBLE_RANGES
from vacuum_service.event_structure import Event
from vacuum_service.log_quality.finding import Anomaly
from vacuum_service.log_quality.spec import EVENT_SPECS, EventSpec


def check(event: Event) -> list[Anomaly]:
    """Report every way a single event departs from the event model."""
    spec = EVENT_SPECS.get(event.event_type)
    if spec is None:
        return [_unknown_type(event)]
    return _source_issues(event, spec) + _payload_issues(event, spec)


def _unknown_type(event: Event) -> Anomaly:
    return Anomaly(
        "UNKNOWN_EVENT_TYPE",
        event.line_number,
        f"'{event.event_type}' is not in the event model. Treated as newer firmware "
        f"and skipped. Add it to spec.py if the model has changed.",
    )


def _source_issues(event: Event, spec: EventSpec) -> list[Anomaly]:
    if event.source == spec.source:
        return []
    return [
        Anomaly(
            "SOURCE_MISMATCH",
            event.line_number,
            f"'{event.event_type}' reports source '{event.source}' but the model "
            f"assigns it to '{spec.source}'.",
        )
    ]


def _payload_issues(event: Event, spec: EventSpec) -> list[Anomaly]:
    return _field_issues(event, spec) + _range_issues(event)


def _field_issues(event: Event, spec: EventSpec) -> list[Anomaly]:
    missing = sorted(spec.fields - event.payload.keys())
    unexpected = sorted(event.payload.keys() - spec.fields)
    if not missing and not unexpected:
        return []
    return [
        Anomaly(
            "PAYLOAD_MISMATCH",
            event.line_number,
            f"'{event.event_type}' payload missing {missing} and carrying "
            f"unexpected {unexpected}. Expected exactly {sorted(spec.fields)}.",
        )
    ]


def _range_issues(event: Event) -> list[Anomaly]:
    return [
        _out_of_range(event, name, value)
        for name, value in event.payload.items()
        if _is_out_of_range(name, value)
    ]


def _is_out_of_range(name: str, value: object) -> bool:
    limits = PLAUSIBLE_RANGES.get(name)
    if limits is None or isinstance(value, bool):
        return False
    return isinstance(value, int | float) and not limits[0] <= value <= limits[1]


def _out_of_range(event: Event, name: str, value: object) -> Anomaly:
    low, high = PLAUSIBLE_RANGES[name]
    return Anomaly(
        "VALUE_OUT_OF_RANGE",
        event.line_number,
        f"'{name}' is {value}, outside the physical range {low} to {high}. "
        f"Suspect a faulty sensor or a firmware defect.",
    )
