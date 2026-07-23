"""Log reading: JSONL lines into events and malformed lines."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from vacuum_service.event_structure import Event
from vacuum_service.log_quality.finding import MalformedLine
from vacuum_service.log_quality.spec import ENVELOPE_FIELDS


class LogFileError(Exception):
    """Raised when the log file cannot be read at all."""


def load(path: Path) -> tuple[list[Event], list[MalformedLine]]:
    """Read every line of a JSONL log, separating readable events from junk."""
    events: list[Event] = []
    malformed: list[MalformedLine] = []
    for line_number, raw in _read_lines(path):
        _place(_parse_line(line_number, raw), events, malformed)
    return events, malformed


def _read_lines(path: Path) -> list[tuple[int, str]]:
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise LogFileError(
            f"Log file not found: {path}. Check the path, or pass a file from the "
            f"logs/ directory. Issue reference SVC0001."
        ) from exc
    except UnicodeDecodeError as exc:
        raise LogFileError(
            f"Log file is not valid UTF-8 text: {path}. Event logs are UTF-8 JSONL; "
            f"this file may be compressed or corrupt. Issue reference SVC0002."
        ) from exc
    return [(n, line) for n, line in enumerate(text.splitlines(), 1) if line.strip()]


def _place(
    record: Event | MalformedLine,
    events: list[Event],
    malformed: list[MalformedLine],
) -> None:
    if isinstance(record, Event):
        events.append(record)
        return
    malformed.append(record)


def _parse_line(line_number: int, raw: str) -> Event | MalformedLine:
    try:
        fields = json.loads(raw)
    except json.JSONDecodeError as exc:
        return MalformedLine(line_number, f"not valid JSON ({exc.msg})", raw)
    return _build_event(line_number, fields, raw)


def _build_event(
    line_number: int, fields: Any, raw: str
) -> Event | MalformedLine:
    if not isinstance(fields, dict):
        return MalformedLine(line_number, "not a JSON object", raw)
    missing = sorted(ENVELOPE_FIELDS - fields.keys())
    if missing:
        return MalformedLine(line_number, f"missing envelope fields {missing}", raw)
    return Event(line_number=line_number, **_envelope(fields))


def _envelope(fields: dict[str, Any]) -> dict[str, Any]:
    return {name: fields[name] for name in ENVELOPE_FIELDS}
