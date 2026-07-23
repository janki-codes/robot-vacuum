# Diagnostic checks catalogue

The tool asks two separate questions, and reports them in two sections:

1. **Log quality** — how far can this data be trusted? Reported once per file.
2. **Service tasks** — what is wrong with the robot? Reported once per session.

---

## Log quality

These describe the log, not the hardware. They never produce a service task, but
they tell a technician how complete the picture is. A log with gaps may be hiding
a fault, so the report says so rather than implying the robot is healthy.

| Finding | What triggers it | What it means |
|---|---|---|
| Unreadable line | A line is not valid JSON, or is missing envelope fields | Usually the last line after a power cut mid-write. Unreadable lines in the middle suggest failing flash storage |
| Unrecognised event type | An `event_type` not in the model | Most likely newer firmware than this tool knows about. The event is skipped, not treated as corruption |
| Event from an unexpected subsystem | `source` does not match the subsystem the model assigns to that event | Either a firmware defect or the model and the robot have drifted apart |
| Fields do not match the model | A payload field is missing or unexpected | The model has no optional fields, so an event carries exactly its listed fields or it is wrong |
| Reading outside its physical range | A numeric payload value falls outside its stated limits | Also raises a service task: a sensor reporting an impossible value is faulty |
| Gap in the event sequence | `seq` jumps forward | Events were dropped on the robot before upload, normally after a connection loss when the buffer wrapped |
| Repeated or out-of-order sequence number | `seq` repeats or decreases | The same event was recorded twice, or the log has been reordered |
| Event impossible from the robot's state | A transition event that the state machine does not allow from the current state | Either an earlier event is missing, or the robot reported something it could not have produced |
| Disagreement between reported and derived state | `controller_telemetry.state` differs from the state derived by replaying transitions | One of the two is wrong; the robot cannot be diagnosed reliably from this log |

---

## Service tasks

Each check runs against one session and produces zero or more tasks. Priorities:

| Priority | Meaning |
|---|---|
| P1 REPLACE/REPAIR | A part failed and ended the run |
| P2 INSPECT | A part is drifting out of spec and needs attention |
| P3 MONITOR | Worth noting, no action needed yet |

### Cleaning

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Bin at capacity | A `bin_full` event appears | P1 | Empty the bin and wipe the full-bin sensor ports. A bin reported full while visibly empty means dirty ports |
| Bin nearly full | Peak `bin_fill_pct` reaches 90% without a `bin_full` | P3 | Empty the bin before the next run |
| Sweeper motor load | Mean `sweeper_ma` over the last three samples is 25% above the first three | P2 | Clear hair from the sweeper bearings and end caps; replace if current stays high |

The sweeper check needs at least six telemetry samples to judge a trend, and reports
nothing on shorter runs rather than guessing.

### Drive

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Wheel stalls | Any `wheel_stall` event | P2 | Clear the wheel housing, check the wheel turns by hand, replace the drive module if stalls continue |
| Traction / caster | Two or more telemetry samples show wheel rotation above 50 rpm with no increase in `distance_m` | P2 | Clear hair from the front caster axle |

The traction check is the only one that depends on two subsystems disagreeing. The
caster has no sensor, so a jam cannot be reported directly — it is visible only as
drive telemetry claiming movement while navigation telemetry shows none.

### Navigation

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Cliff sensor fault | Any `cliff_fault` event | P1 | Wipe all four cliff sensor windows; replace if the fault repeats on a clean floor |
| Localisation | Any `localization_lost` event, or mean `localization_confidence` below 0.6 | P2 | Wipe the camera window; if clean, check room lighting — this model navigates by camera |

### Power

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Battery temperature | Any `battery_temp_warning` event | P2 | Check the battery bay for debris blocking airflow; replace if warnings continue at room temperature |
| Battery endurance | `battery_low` reported after less than 40% of charge was drawn | P1 | Run a full charge cycle and retest; a battery failing this has lost capacity |

### Docking

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Docking failure | Any `dock_not_found` event | P1 | Confirm the Home Base is powered with 0.5 m clear either side and 1.2 m in front; wipe both IR windows |
| Docking retries | `dock_contact` succeeded on attempt 2 or later | P3 | Check for clutter near the Home Base; rising attempt counts precede failures |

### Connectivity

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Connection dropout | Any `connection_lost` event | P2 if `rssi_dbm` fell below -75, otherwise P3 | Check Wi-Fi coverage in the zones being cleaned when the connection dropped |

### Sensors

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Impossible readings | Any value outside its physical range | P2 | Identify the reporting subsystem from the log line and test that sensor directly |

### Returns home

| Check | Triggers when | Priority | Action |
|---|---|---|---|
| Did not return home | The session ends in a state other than `idle` or `charging` | P2 | Work through the higher-priority tasks, then run a full test cycle and confirm the robot docks |

---

## Thresholds

Every limit lives in `src/vacuum_service/limits.toml`. Change a number there and the
check that uses it changes with it; no check defines its own, and no default is
hard-coded.

These are plausible starting points and should be tuned against fleet data.

| Setting | Decides |
|---|---|
| `sweeper_rise_fraction` | How far sweeper current may climb across a run |
| `sweeper_trend_window` | Samples averaged at each end to measure that climb |
| `bin_fill_warning_pct` | Peak fill that warns when no `bin_full` was reported |
| `moving_wheel_rpm` | Wheel speed above which the robot should be covering ground |
| `stalled_sample_threshold` | Samples of turning-without-progress before flagging |
| `low_confidence` | Mean localisation confidence judged unreliable |
| `short_run_drain_pct` | Charge drawn below which `battery_low` suggests lost capacity |
| `retry_warning_threshold` | Docking attempt from which retries are reported |
| `weak_signal_dbm` | Signal below which a dropout is blamed on coverage |
| `completed_states` | States a session may end in and count as finished |

The physical ranges used to spot impossible readings live in the same file, under
`[plausible_ranges]`. They answer a different question — what a working sensor can
report, rather than when a component is misbehaving — which is why they are a
separate section.

## Adding a check

Write a function taking a `Session` and returning `list[ServiceTask]`, put it in the
relevant `diagnostics/` module, and add it to `ALL_CHECKS` in
`diagnostics/__init__.py`. Add a row to this catalogue in the same change.
