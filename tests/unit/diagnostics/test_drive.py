from __future__ import annotations

import pytest

from vacuum_service.diagnostics import drive
from vacuum_service.service_tasks import Priority


@pytest.fixture
def drive_telemetry(make_event):
    def build(distances: list[float], rpm: int = 220):
        return [
            make_event(
                "drive_telemetry",
                "drive",
                {"distance_m": distance, "left_wheel_rpm": rpm},
                seq=index,
            )
            for index, distance in enumerate(distances, 1)
        ]

    return build


def test_wheels_turning_without_progress_flags_the_caster(make_session, drive_telemetry):
    events = drive_telemetry([10.0, 10.0, 10.0, 10.0])

    tasks = drive.check_traction(make_session(events))

    assert "caster" in tasks[0].component.lower()


def test_normal_progress_does_not_flag_the_caster(make_session, drive_telemetry):
    events = drive_telemetry([4.0, 8.0, 12.0, 16.0])

    assert drive.check_traction(make_session(events)) == []


def test_stationary_robot_does_not_flag_the_caster(make_session, drive_telemetry):
    events = drive_telemetry([10.0, 10.0, 10.0, 10.0], rpm=0)

    assert drive.check_traction(make_session(events)) == []


def test_wheel_stall_asks_for_an_inspection(make_session, make_event):
    events = [
        make_event("wheel_stall", "drive", {"wheel": "left", "motor_current_ma": 940})
    ]

    tasks = drive.check_wheel_stalls(make_session(events))

    assert tasks[0].priority is Priority.INSPECT
