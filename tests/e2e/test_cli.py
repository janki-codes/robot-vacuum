from __future__ import annotations

from pathlib import Path

from vacuum_service.cli import EXIT_ACTION_REQUIRED, EXIT_LOG_UNREADABLE, EXIT_OK, main

EXAMPLE_LOGS = Path(__file__).resolve().parents[2] / "logs"


def test_missing_file_exits_with_the_unreadable_code(tmp_path, capsys):
    assert main([str(tmp_path / "absent.jsonl")]) == EXIT_LOG_UNREADABLE


def test_missing_file_tells_the_reader_how_to_fix_it(tmp_path, capsys):
    main([str(tmp_path / "absent.jsonl")])

    assert "Log file not found" in capsys.readouterr().err


def test_valid_example_log_needs_no_service_action(capsys):
    exit_code = main([str(EXAMPLE_LOGS / "valid_session.jsonl")])

    assert exit_code == EXIT_OK


def test_imperfect_example_log_reports_tasks(capsys):
    main([str(EXAMPLE_LOGS / "imperfect_session.jsonl")])

    assert "SERVICE REPORT" in capsys.readouterr().out


def test_fail_on_findings_signals_a_replacement_is_needed(capsys):
    exit_code = main(
        [str(EXAMPLE_LOGS / "imperfect_session.jsonl"), "--fail-on-findings"]
    )

    assert exit_code == EXIT_ACTION_REQUIRED
