"""The event model, as data."""

from __future__ import annotations

from dataclasses import dataclass

ENVELOPE_FIELDS = frozenset(
    {
        "event_id",
        "timestamp",
        "session_id",
        "seq",
        "source",
        "event_type",
        "severity",
        "schema_version",
        "payload",
    }
)


@dataclass(frozen=True)
class EventSpec:
    """What the model requires of one event type."""

    source: str
    severity: str
    fields: frozenset[str]


def _spec(source: str, severity: str, *fields: str) -> EventSpec:
    return EventSpec(source, severity, frozenset(fields))


TRANSITION_EVENTS: dict[str, EventSpec] = {
    "post_passed": _spec("controller", "info"),
    "post_failed": _spec("controller", "error", "failed_subsystem"),
    "start_clean_signal_received": _spec("controller", "info", "origin"),
    "dock_signal_received": _spec("controller", "info", "origin"),
    "bin_full": _spec("cleaning", "error", "fill_estimate_pct"),
    "sweeper_jam": _spec("cleaning", "error", "component", "motor_current_ma"),
    "cliff_fault": _spec("navigation", "error", "sensor"),
    "coverage_complete": _spec("navigation", "info", "coverage_pct", "area_sqm"),
    "stuck": _spec("drive", "error", "duration_s"),
    "hardware_failure": _spec("controller", "error", "subsystem", "detail"),
    "battery_low": _spec("charging", "info", "level_pct"),
    "charge_complete": _spec("charging", "info", "level_pct"),
    "dock_contact": _spec("docking", "info", "attempts"),
    "dock_not_found": _spec("docking", "error", "attempts", "duration_s"),
}

OBSERVATIONAL_EVENTS: dict[str, EventSpec] = {
    "session_started": _spec("controller", "info", "trigger"),
    "cliff_detected": _spec("navigation", "info", "sensor"),
    "localization_lost": _spec("navigation", "warning", "last_known_zone"),
    "wheel_stall": _spec("drive", "warning", "wheel", "motor_current_ma"),
    "battery_temp_warning": _spec("charging", "warning", "temp_c"),
    "virtual_barrier_detected": _spec("navigation", "info"),
    "button_pressed": _spec("user_interaction", "info", "button"),
    "led": _spec("user_interaction", "info", "led_state"),
    "speaker": _spec("user_interaction", "info", "sound"),
    "connection_lost": _spec("connectivity", "warning"),
    "connection_restored": _spec("connectivity", "info", "buffered_count"),
}

TELEMETRY_EVENTS: dict[str, EventSpec] = {
    "cleaning_telemetry": _spec(
        "cleaning", "info", "vacuum_rpm", "bin_fill_pct", "sweeper_ma", "side_brush_ma"
    ),
    "navigation_telemetry": _spec(
        "navigation", "info", "coverage_pct", "localization_confidence", "zone"
    ),
    "drive_telemetry": _spec(
        "drive", "info", "left_wheel_rpm", "right_wheel_rpm", "distance_m", "heading_deg"
    ),
    "charging_telemetry": _spec(
        "charging", "info", "level_pct", "charging", "temp_c", "current_ma"
    ),
    "docking_telemetry": _spec("docking", "info", "beacon_visible", "beacon_strength"),
    "connectivity_telemetry": _spec("connectivity", "info", "connected", "rssi_dbm"),
    "controller_telemetry": _spec("controller", "info", "state", "uptime_s"),
}

EVENT_SPECS: dict[str, EventSpec] = {
    **TRANSITION_EVENTS,
    **OBSERVATIONAL_EVENTS,
    **TELEMETRY_EVENTS,
}

INITIAL_STATE = "POST"

TRANSITIONS: dict[tuple[str, str], str] = {
    ("POST", "post_passed"): "idle",
    ("POST", "post_failed"): "fault",
    ("idle", "start_clean_signal_received"): "cleaning",
    ("cleaning", "dock_signal_received"): "return_to_dock",
    ("cleaning", "battery_low"): "return_to_dock",
    ("cleaning", "coverage_complete"): "return_to_dock",
    ("cleaning", "sweeper_jam"): "fault",
    ("cleaning", "stuck"): "fault",
    ("cleaning", "cliff_fault"): "fault",
    ("cleaning", "hardware_failure"): "fault",
    ("cleaning", "bin_full"): "fault",
    ("return_to_dock", "dock_contact"): "charging",
    ("return_to_dock", "dock_not_found"): "fault",
    ("charging", "charge_complete"): "idle",
}

