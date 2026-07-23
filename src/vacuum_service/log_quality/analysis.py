"""One analysed log file: its sessions and its quality problems."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from vacuum_service.log_quality.finding import Anomaly, MalformedLine
from vacuum_service.log_quality.loader import load
from vacuum_service.log_quality.session import Session, split


@dataclass(frozen=True)
class Analysis:
    """Everything read from one log file.

    Log quality and robot health are kept apart: a technician needs to know how
    far to trust the data before acting on what it says.
    """

    source_file: Path
    sessions: list[Session]
    malformed: list[MalformedLine]

    @property
    def validity_findings(self) -> list[Anomaly]:
        return self._collect("validity_findings")

    @property
    def sequence_findings(self) -> list[Anomaly]:
        return self._collect("sequence_findings")

    @property
    def has_quality_problems(self) -> bool:
        return bool(self.malformed or self.validity_findings or self.sequence_findings)

    @property
    def event_count(self) -> int:
        return sum(len(session.events) for session in self.sessions)

    def _collect(self, attribute: str) -> list[Anomaly]:
        return [
            finding
            for session in self.sessions
            for finding in getattr(session, attribute)
        ]


def analyse(path: Path) -> Analysis:
    """Load a log file, validate it, and split it into sessions."""
    events, malformed = load(path)
    return Analysis(source_file=path, sessions=split(events), malformed=malformed)
