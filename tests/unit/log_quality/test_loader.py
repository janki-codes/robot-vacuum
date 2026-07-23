from __future__ import annotations

from pathlib import Path

import pytest

from vacuum_service.log_quality.loader import LogFileError, load


def test_reads_a_well_formed_event(write_log, envelope):
    path = write_log([envelope("post_passed", "controller", 1)])

    events, malformed = load(path)

    assert [event.event_type for event in events] == ["post_passed"]
    assert malformed == []


def test_records_line_numbers_for_later_reporting(write_log, envelope):
    path = write_log(
        [envelope("post_passed", "controller", 1), envelope("led", "user_interaction", 2)]
    )

    events, _ = load(path)

    assert [event.line_number for event in events] == [1, 2]


def test_unparseable_line_becomes_malformed_not_an_exception(write_log, envelope):
    path = write_log([envelope("post_passed", "controller", 1), '{"truncated":'])

    events, malformed = load(path)

    assert len(events) == 1
    assert malformed[0].line_number == 2


def test_line_missing_envelope_fields_is_malformed(write_log):
    path = write_log([{"event_type": "post_passed"}])

    _, malformed = load(path)

    assert "missing envelope fields" in malformed[0].reason


def test_blank_lines_are_skipped(write_log, envelope):
    path = write_log([envelope("post_passed", "controller", 1), "", "  "])

    events, malformed = load(path)

    assert len(events) == 1
    assert malformed == []


def test_missing_file_explains_how_to_fix_it(tmp_path: Path):
    with pytest.raises(LogFileError) as error:
        load(tmp_path / "absent.jsonl")

    assert "Log file not found" in str(error.value)
    assert "SVC0001" in str(error.value)
