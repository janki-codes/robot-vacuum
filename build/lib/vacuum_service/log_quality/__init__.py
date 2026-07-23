"""Log quality: reading a log and judging how far it can be trusted.

This package is self-contained. It owns the event model, reads the file, checks
every event, replays the state machine, and splits the result into sessions. It
knows nothing about robot hardware or service work.

`diagnostics/` consumes the `Session` objects produced here. The dependency runs
one way only.
"""

from __future__ import annotations

from vacuum_service.log_quality.analysis import Analysis, analyse
from vacuum_service.log_quality.finding import Anomaly, MalformedLine
from vacuum_service.log_quality.loader import LogFileError, load
from vacuum_service.log_quality.replay import Replay, replay
from vacuum_service.log_quality.session import Session, split
from vacuum_service.log_quality.validator import check

__all__ = [
    "Analysis",
    "Anomaly",
    "LogFileError",
    "MalformedLine",
    "Replay",
    "Session",
    "analyse",
    "check",
    "load",
    "replay",
    "split",
]
