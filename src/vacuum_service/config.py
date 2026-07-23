"""Tunable limits, loaded from limits.toml.

Sits outside both `log_quality/` and `diagnostics/` because both read from it:
one to judge whether a reading is physically possible, the other to judge whether
a component is misbehaving.
"""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

LIMITS_FILE = Path(__file__).with_name("limits.toml")


class ConfigError(Exception):
    """Raised when the limits file is missing, malformed or incomplete."""


def _load(path: Path) -> dict[str, Any]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ConfigError(
            f"Limits file not found: {path}. It ships with the package, so a "
            f"missing file means a broken install. Reinstall with "
            f"'pip install -e .'. Issue reference SVC0010."
        ) from exc
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(
            f"Limits file is not valid TOML: {path}. {exc} "
            f"Issue reference SVC0011."
        ) from exc


def _section(data: dict[str, Any], name: str) -> dict[str, Any]:
    try:
        return data[name]
    except KeyError as exc:
        raise ConfigError(
            f"Limits file {LIMITS_FILE} has no [{name}] section. Expected sections "
            f"are [plausible_ranges] and [nominal_hardware_limits]. "
            f"Issue reference SVC0012."
        ) from exc


def _limit(section: dict[str, Any], name: str) -> Any:
    try:
        return section[name]
    except KeyError as exc:
        raise ConfigError(
            f"Limits file {LIMITS_FILE} is missing '{name}'. Every limit must be "
            f"set; there are no defaults in the code. Issue reference SVC0013."
        ) from exc


_data = _load(LIMITS_FILE)
_ranges = _section(_data, "plausible_ranges")
_limits = _section(_data, "nominal_hardware_limits")

PLAUSIBLE_RANGES: dict[str, tuple[float, float]] = {
    field: (low, high) for field, (low, high) in _ranges.items()
}

SWEEPER_RISE_FRACTION: float = _limit(_limits, "sweeper_rise_fraction")
SWEEPER_TREND_WINDOW: int = _limit(_limits, "sweeper_trend_window")
BIN_FILL_WARNING_PCT: int = _limit(_limits, "bin_fill_warning_pct")
MOVING_WHEEL_RPM: int = _limit(_limits, "moving_wheel_rpm")
STALLED_SAMPLE_THRESHOLD: int = _limit(_limits, "stalled_sample_threshold")
LOW_CONFIDENCE: float = _limit(_limits, "low_confidence")
SHORT_RUN_DRAIN_PCT: int = _limit(_limits, "short_run_drain_pct")
RETRY_WARNING_THRESHOLD: int = _limit(_limits, "retry_warning_threshold")
WEAK_SIGNAL_DBM: int = _limit(_limits, "weak_signal_dbm")
COMPLETED_STATES: frozenset[str] = frozenset(_limit(_limits, "completed_states"))
