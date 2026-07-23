# README

## Overview

This repo contains a tool for understanding logs for a robot vacuum (similar to an iRobot Roomba 965) with the purpose of guiding a regular service of the machine for service technicians. More information about the systems, physical components and features of this hardware representative is available in the [hardware guide](./hardware_guide.md).

This tool requires a single log file from a previous session to provide a prioritised list of tasks to complete the service. An overview of the process to obtain log files is out of scope for the guide. 

A [list of all hardware checks](./hardware_checks.md) performed is available to review.

Tasks carry one of three priorities:

| Priority | Meaning |
|---|---|
| P1 REPLACE/REPAIR | A part failed and ended the run |
| P2 INSPECT | A part is drifting out of spec and needs attention |
| P3 MONITOR | Worth noting, no action needed yet |

This guide provides instructions for:
- [building the tool](#building-the-log-analyser-tool)
- [running the tool](#running-the-log-analyser-tool)
- [developing the tool further](#developer-notes)

## Building the log analyser tool 

### With Docker

```
docker build -t vacuum-service:1.0.0 .
```

### Without Docker

Requires Python 3.11 or newer. 

```
python -m venv .venv
.venv/bin/pip install -e ".[dev]"
```

## Running the log analyser tool 


### With Docker

Mount the directory holding your logs at `/logs`. The image contains no logs, so
inspecting a new one needs no rebuild.

```
docker run --rm -v "$PWD/logs:/logs:ro" vacuum-service:1.0.0 /logs/valid_session.jsonl
docker run --rm -v "$PWD/logs:/logs:ro" vacuum-service:1.0.0 /logs/imperfect_session.jsonl
```

### Without Docker

```
.venv/bin/vacuum-service logs/valid_session.jsonl
.venv/bin/vacuum-service logs/imperfect_session.jsonl
```

### Options

```
vacuum-service LOG_FILE [--fail-on-findings]
```

`--fail-on-findings` exits 1 when any P1 task is present, for use in a workshop
check-in script.

Exit codes: `0` no action required, `1` a replacement or repair is needed (only with
`--fail-on-findings`), `2` the log could not be read.

### Example output

Running against `logs/imperfect_session.jsonl`:

```
========================================================================
SERVICE REPORT  imperfect_session.jsonl
========================================================================
Events read      76
Unreadable lines 2
Final state      fault

8 tasks: 2 x P1 REPLACE/REPAIR, 4 x P2 INSPECT, 2 x P3 MONITOR

1. [P1 REPLACE/REPAIR] Docking / Home Base
   Finding  Robot could not find its Home Base and ended in a fault
   Evidence dock_not_found after 3 attempts over 94 seconds
   Action   Confirm the Home Base is powered and has clear space around it: 0.5 m
            either side and 1.2 m in front. Wipe the IR receiver window on the
            robot and the beacon window on the base, then retest docking.
```

### The example logs

- `logs/valid_session.jsonl` — a normal run that completes and docks. It still
  produces two P2 tasks from telemetry trends, showing that a clean run yields
  useful service signal.
- `logs/imperfect_session.jsonl` — the same robot with seven classes of log defect:
  truncated lines, an unknown event type, out-of-range sensor readings, a sequence
  gap after a connection loss, an event impossible from the current state, a
  duplicated sequence number, and a log ending mid-write.

## Developer notes 

Tasks come from three kinds of finding:

- **Reported faults.** The robot said something broke, and the tool adds the service action. A technician does not need to know that `bin_full` on a visibly empty bin means dirty sensor ports.
- **Trends.** Nothing failed, but a component is degrading. Sweeper motor current
  climbing 25% across a run means hair is winding up before it jams.
- **Cross-subsystem inference.** No subsystem reported a fault, but two disagree.
  Wheels turning while distance stays flat means a jammed caster wheel, which has no sensor of its own and cannot report anything.


### Layout

```
log_quality/  is this log sound?
  spec.py       the event model as data
  finding.py    MalformedLine, Anomaly
  loader.py     read JSONL, separating readable events from unreadable lines
  validator.py  check each event against the model: source, payload, ranges
  replay.py     walk the state machine to find impossible sequences
  session.py    split events into sessions, replaying each independently
  analysis.py   one file: its sessions, and how far it can be trusted

diagnostics/  is this robot healthy?
  cleaning.py, drive.py, navigation.py, power.py, docking.py,
  connectivity.py, sensors.py, returns_home.py

limits.toml         every tunable number, in one editable file
config.py           load limits.toml; read by both packages above
generate_report.py  render log quality, then tasks per session
cli.py              argument parsing and exit codes
event_structure.py  Event, the one type both halves share
service_tasks.py    ServiceTask, Priority
text_helpers.py     wording helpers for the report
```

### How the pieces fit together

Data flows one way, left to right. Nothing downstream writes back upstream, so each
stage can be tested against a hand-built input.

```mermaid
flowchart TD
    subgraph reading[log_quality]
        LOG[(JSONL log file)]
        LOADER["loader.load()"]
        EVENT["Event"]
        MALFORMED["MalformedLine"]
    end

    subgraph checking[log_quality]
        VALIDATOR["validator.check()"]
        REPLAY["Replay"]
        ANOMALY["Anomaly"]
    end

    subgraph grouping[Grouping]
        SPLIT["session.split()"]
        SESSION["Session"]
        ANALYSIS["Analysis"]
    end

    subgraph diagnosing[diagnostics]
        CHECKS["diagnostics.ALL_CHECKS"]
        TASK["ServiceTask"]
    end

    subgraph output[Output]
        REPORT["generate_report.render()"]
        CLI["cli.main()"]
    end

    SPEC["spec.py<br/>EVENT_SPECS, TRANSITIONS,<br/>NUMERIC_RANGES"]

    LOG --> LOADER
    LOADER --> EVENT
    LOADER --> MALFORMED
    EVENT --> SPLIT
    SPLIT --> SESSION
    SESSION --> VALIDATOR
    SESSION --> REPLAY
    VALIDATOR --> ANOMALY
    REPLAY --> ANOMALY
    ANOMALY --> SESSION
    SESSION --> ANALYSIS
    MALFORMED --> ANALYSIS
    SESSION --> CHECKS
    CHECKS --> TASK
    TASK --> REPORT
    ANALYSIS --> REPORT
    REPORT --> CLI

    SPEC -.-> VALIDATOR
    SPEC -.-> REPLAY
```

`spec.py` holds the event model as data and is read by the validator and the replay.
It is the one module both depend on, and the only place an event type is defined.

`log_quality/` is self-contained. It owns the event model, reads the file, checks
every event, replays the state machine, and splits the result into sessions. It
depends on nothing but `event_structure.py`, so it can be read start to finish on
its own.

`diagnostics/` consumes the `Session` objects it produces, importing only from the
package's public surface — nothing outside reaches into a `log_quality` module.
**The dependency runs one way**: nothing in `log_quality/` knows that service tasks
exist.

The report has two sections because the tool answers two separate questions: how far
can this log be trusted, and what is wrong with the robot. Log-quality findings are
reported once for the file; service tasks are reported per session, so a log holding
several runs gives a task list for each.

An out-of-range reading is the one finding that appears in both. It is a schema
violation *and* evidence of a faulty sensor, so validation classifies events rather
than filtering them out.

| Type | Module | Role |
|---|---|---|
| `Event` | `event_structure.py` | One well-formed log record. The only type both halves share |
| `MalformedLine` | `log_quality/finding.py` | A line that could not be read, kept with its line number |
| `Anomaly` | `log_quality/finding.py` | A problem with the log: bad schema, impossible sequence |
| `EventSpec` | `log_quality/spec.py` | What the model requires of one event type |
| `Replay` | `log_quality/replay.py` | The state machine walked forward over one session |
| `Session` | `log_quality/session.py` | One cleaning session, its outcome and its findings |
| `Analysis` | `log_quality/analysis.py` | One log file: its sessions and its quality problems |
| `ServiceTask` | `service_tasks.py` | One action for a technician, with its evidence |
| `Priority` | `service_tasks.py` | P1 replace, P2 inspect, P3 monitor; sorts the task list |

### Checks catalogue

Every check the tool performs, in plain English, is listed in
[the checks catalogue](./hardware_checks.md), along with what triggers it, the priority it
produces, and where its thresholds live.

### Adding a diagnostic check

Write a function taking a `Session` and returning `list[ServiceTask]`, put it in the
relevant `diagnostics/` module, and add it to `ALL_CHECKS` in
`diagnostics/__init__.py`. Add a row to [the catalogue](./hardware_checks.md) in the same change.

### Tests

```
.venv/bin/python -m pytest
.venv/bin/ruff check .
```

71 tests, mirroring the source layout:

```
tests/unit/log_quality/   27  loader, validator, replay and session splitting
tests/unit/diagnostics/   29  one file per diagnostic module
tests/unit/                2  shared helpers
tests/integration/         8  the whole pipeline over a real file
tests/e2e/                 5  the CLI against the real example logs
```

Example logs are used as end-to-end fixtures in `tests/e2e/test_cli.py`, so a change
that breaks the documented commands fails the suite.

### Keeping the model and the code in step

`src/vacuum_service/spec.py` is the event model expressed as data. **Change it in the
same commit as `event_model.md`.** A divergence silently changes what the tool
accepts, and no test will catch it.

## Future work
- Compare multiple log files over time to catch hardware faults early.

## Event model 
For more information on how events interact and the log format used by this tool, see the [event model guide](./event_model.md)

## Use of AI
An outline for [how AI has been used in this tool's development](./use_of_ai.md) is available to read.
