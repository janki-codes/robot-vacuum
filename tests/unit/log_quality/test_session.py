from __future__ import annotations

from dataclasses import replace

import pytest

from vacuum_service.log_quality import split

OTHER_SESSION = "99999999-8888-7777-6666-555555555555"


@pytest.fixture
def other_session(make_event):
    def build(event_type: str, source: str, payload: dict | None = None):
        event = make_event(event_type, source, payload, seq=1)
        return replace(event, session_id=OTHER_SESSION)

    return build


def test_events_sharing_a_session_id_form_one_session(make_event):
    events = [make_event("post_passed", "controller", seq=n) for n in (1, 2)]

    assert len(split(events)) == 1


def test_different_session_ids_form_separate_sessions(make_event, other_session):
    events = [
        make_event("post_passed", "controller", seq=1),
        other_session("post_passed", "controller"),
    ]

    assert len(split(events)) == 2


def test_sessions_keep_the_order_they_first_appear(make_event, other_session):
    events = [
        other_session("post_passed", "controller"),
        make_event("post_passed", "controller", seq=1),
    ]

    assert split(events)[0].session_id == OTHER_SESSION


def test_each_session_is_replayed_independently(make_event, other_session):
    events = [
        make_event("post_passed", "controller", seq=1),
        other_session("post_failed", "controller", {"failed_subsystem": "drive"}),
    ]

    assert [session.final_state for session in split(events)] == ["idle", "fault"]


def test_sequence_numbers_restarting_per_session_is_not_a_gap(make_event, other_session):
    events = [
        make_event("post_passed", "controller", seq=1),
        other_session("post_passed", "controller"),
    ]

    assert [session.sequence_findings for session in split(events)] == [[], []]


def test_no_events_produce_no_sessions():
    assert split([]) == []
