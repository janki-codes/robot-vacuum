"""Builders for the small, explicit logs the tests are written against."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from vacuum_service.event_structure import Event

SESSION_ID = "11111111-2222-3333-4444-555555555555"


@pytest.fixture
def make_event():
    def build(
        event_type: str,
        source: str,
        payload: dict[str, Any] | None = None,
        seq: int = 1,
        severity: str = "info",
        line_number: int = 1,
    ) -> Event:
        return Event(
            line_number=line_number,
            event_id=f"id-{seq}",
            timestamp="2026-07-23T09:00:00Z",
            session_id=SESSION_ID,
            seq=seq,
            source=source,
            event_type=event_type,
            severity=severity,
            schema_version="1.0",
            payload=payload or {},
        )

    return build


@pytest.fixture
def write_log(tmp_path: Path):
    def build(records: list[dict[str, Any] | str]) -> Path:
        lines = [r if isinstance(r, str) else json.dumps(r) for r in records]
        path = tmp_path / "session.jsonl"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return path

    return build


@pytest.fixture
def envelope():
    def build(event_type: str, source: str, seq: int, **payload: Any) -> dict[str, Any]:
        return {
            "event_id": f"id-{seq}",
            "timestamp": "2026-07-23T09:00:00Z",
            "session_id": SESSION_ID,
            "seq": seq,
            "source": source,
            "event_type": event_type,
            "severity": "info",
            "schema_version": "1.0",
            "payload": payload,
        }

    return build
