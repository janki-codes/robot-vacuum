"""Render a service report."""

from __future__ import annotations

from vacuum_service.diagnostics import diagnose
from vacuum_service.log_quality import Analysis, Anomaly, Session
from vacuum_service.service_tasks import Priority, ServiceTask
from vacuum_service.text_helpers import count_of

_RULE = "=" * 72
_DIVIDER = "-" * 72
_MAX_EXAMPLES = 5

_QUALITY_HEADLINES = {
    "UNKNOWN_EVENT_TYPE": ("unrecognised event type", "unrecognised event types"),
    "SOURCE_MISMATCH": (
        "event reported by an unexpected subsystem",
        "events reported by an unexpected subsystem",
    ),
    "PAYLOAD_MISMATCH": (
        "event whose fields do not match the model",
        "events whose fields do not match the model",
    ),
    "VALUE_OUT_OF_RANGE": (
        "reading outside its physical range",
        "readings outside their physical range",
    ),
    "SEQ_GAP": ("gap in the event sequence", "gaps in the event sequence"),
    "SEQ_NOT_INCREASING": (
        "repeated or out-of-order sequence number",
        "repeated or out-of-order sequence numbers",
    ),
    "ILLEGAL_TRANSITION": (
        "event impossible from the robot's state",
        "events impossible from the robot's state",
    ),
    "STATE_DISAGREEMENT": (
        "disagreement between reported and derived state",
        "disagreements between reported and derived state",
    ),
}


def render(analysis: Analysis) -> str:
    """Build the full technician-facing report."""
    sections = [_header(analysis), _quality(analysis), _sessions(analysis)]
    return "\n".join(section for section in sections if section)


def _header(analysis: Analysis) -> str:
    return "\n".join(
        [
            _RULE,
            f"SERVICE REPORT  {analysis.source_file.name}",
            _RULE,
            f"Events read   {analysis.event_count}",
            f"Sessions      {len(analysis.sessions)}",
            "",
        ]
    )


def _quality(analysis: Analysis) -> str:
    if not analysis.has_quality_problems:
        return "LOG QUALITY\nNo problems found. The findings below cover the whole run.\n"
    return "\n".join(["LOG QUALITY", *_quality_lines(analysis), _quality_caveat(), ""])


def _quality_lines(analysis: Analysis) -> list[str]:
    lines = _malformed_lines(analysis)
    findings = analysis.validity_findings + analysis.sequence_findings
    return lines + [_quality_line(code, findings) for code in _codes_present(findings)]


def _malformed_lines(analysis: Analysis) -> list[str]:
    if not analysis.malformed:
        return []
    numbers = ", ".join(str(entry.line_number) for entry in analysis.malformed)
    return [f"  {count_of(len(analysis.malformed), 'unreadable line')}: {numbers}"]


def _codes_present(findings: list[Anomaly]) -> list[str]:
    return sorted({finding.code for finding in findings})


def _quality_line(code: str, findings: list[Anomaly]) -> str:
    matching = [finding for finding in findings if finding.code == code]
    numbers = ", ".join(str(finding.line_number) for finding in matching[:_MAX_EXAMPLES])
    label = "line" if len(matching) == 1 else "lines"
    return f"  {len(matching)} {_headline(code, len(matching))} ({label} {numbers})"


def _headline(code: str, quantity: int) -> str:
    singular, plural = _QUALITY_HEADLINES.get(code, (code, code))
    return singular if quantity == 1 else plural


def _quality_caveat() -> str:
    return (
        "\n  Treat the findings below as partial: faults may have occurred in the\n"
        "  events this log is missing."
    )


def _sessions(analysis: Analysis) -> str:
    return "\n".join(_session(session) for session in analysis.sessions)


def _session(session: Session) -> str:
    tasks = diagnose(session)
    return "\n".join(
        [
            _DIVIDER,
            f"SESSION {session.short_id}   ended in '{session.final_state}'",
            _DIVIDER,
            _summary(tasks),
            _task_list(tasks),
        ]
    )


def _summary(tasks: list[ServiceTask]) -> str:
    if not tasks:
        return "No service action required. All subsystems reported within limits.\n"
    counts = (f"{_count(tasks, p)} x {p.label}" for p in Priority if _count(tasks, p))
    return f"{count_of(len(tasks), 'task')}: " + ", ".join(counts) + "\n"


def _count(tasks: list[ServiceTask], priority: Priority) -> int:
    return sum(1 for task in tasks if task.priority is priority)


def _task_list(tasks: list[ServiceTask]) -> str:
    return "\n".join(_task(number, task) for number, task in enumerate(tasks, 1))


def _task(number: int, task: ServiceTask) -> str:
    return "\n".join(
        [
            f"{number}. [{task.priority.label}] {task.component}",
            f"   Finding  {task.finding}",
            f"   Evidence {task.evidence}",
            f"   Action   {task.action}",
            "",
        ]
    )
