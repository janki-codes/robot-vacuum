"""Command line entry point."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from vacuum_service.diagnostics import diagnose
from vacuum_service.generate_report import render
from vacuum_service.log_quality import Analysis, LogFileError, analyse
from vacuum_service.service_tasks import Priority

EXIT_OK = 0
EXIT_ACTION_REQUIRED = 1
EXIT_LOG_UNREADABLE = 2


def main(argv: list[str] | None = None) -> int:
    """Print a prioritised service report. Returns the process exit code."""
    arguments = _parse_arguments(argv)
    try:
        analysis = _print_report(arguments.log_file)
    except LogFileError as error:
        print(f"Error: {error}", file=sys.stderr)
        return EXIT_LOG_UNREADABLE
    return _exit_code(analysis, arguments.fail_on_findings)


def _print_report(log_file: Path) -> Analysis:
    analysis = analyse(log_file)
    print(render(analysis))
    return analysis


def _exit_code(analysis: Analysis, fail_on_findings: bool) -> int:
    if fail_on_findings and _needs_replacement(analysis):
        return EXIT_ACTION_REQUIRED
    return EXIT_OK


def _needs_replacement(analysis: Analysis) -> bool:
    return any(
        task.priority is Priority.REPLACE
        for session in analysis.sessions
        for task in diagnose(session)
    )


def _parse_arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="vacuum-service",
        description=(
            "Read a robot vacuum event log and report what a service technician "
            "should do, most urgent task first."
        ),
    )
    parser.add_argument("log_file", type=Path, help="path to a JSONL event log")
    parser.add_argument(
        "--fail-on-findings",
        action="store_true",
        help="exit 1 when any task needs a replacement or repair",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(main())
