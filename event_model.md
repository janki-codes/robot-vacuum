#  An Illustrative Robot Event Model

## Overview 

This event model includes:
- an overview of the subsystems 
- a state machine for the robot vacuum

## Subsystem overview 
The robot has a controller and 7 hardware subsystems:
- cleaning: brushes, vacuum motor, filter (passive), acoustic sensor, bin full sensor
- navigation: camera, cliff sensors, optical sensor
- charging: battery, charge contacts, temperature sensor
- user interaction: 2 physical buttons (Home, Clean), speaker, LED
- connectivity: wifi
- docking: IR receiver (to home base), charge contacts, home base 
- drive: drive motor, wheels, caster wheel (passive)

## State Machine 

This diagram represents the states the robot vacuum flows through for nominal operation. 

```mermaid
  stateDiagram-v2
    POST: Power On Self Test (POST) 
      [*] --> POST

      POST --> idle: post_passed
      POST --> fault: post_failed

      idle --> cleaning: start_clean_signal_received

      cleaning --> return_to_dock: dock_signal_received

      cleaning --> return_to_dock: battery_low
      cleaning --> return_to_dock: coverage_complete
      cleaning --> fault: sweeper_jam / stuck / cliff_fault / hardware_failure / bin_full

      return_to_dock --> charging: dock_contact
      return_to_dock --> fault: dock_not_found

      charging --> idle: charge_complete

      fault --> [*]
```

Causes leading to "Fault" State:
- Sweeper Jam
- Stuck while navigating 
- Cliff fault
- Hardware failure 
- Dock not found
- Bin full

On error, raise warning to user through speaker and LEDs. Robot is unable to resume. 

Causes leading to warning logs:
- Hardware records values outside expected range 

## Event model schema 

Each subsystem in the robot publishes events continuously with the following schema: 

| Field | Type | Required | Description |
|---|---|---|---|
| `event_id` | string (UUIDv4) | yes | Unique per event. Assigned by the controller. |
| `timestamp` | string (ISO 8601, UTC) | yes | Robot clock at time of emission. |
| `session_id` | string (UUIDv4) | yes | Assigned by the controller. |
| `seq` | integer | yes | Counter within a session. Assigned by the controller. |
| `source` | enum | yes | Emitting subsystem. |
| `event_type` | string | yes | See event type tables. |
| `severity` | enum | yes | `info` \| `warning` \| `error` |
| `schema_version` | string | yes | `"1.0"`. |
| `payload` | object | yes | Type-specific fields. `{}` when the type has none. |

Example line:

```json
{"event_id":"6f1c8a20-...","timestamp":"2026-07-23T09:14:02Z","seq":18,"session_id":"a3d91f04-...","source":"cleaning","event_type":"bin_full","severity":"error","schema_version":"1.0","payload":{"fill_estimate_pct":98}}
```

### Event types

| `event_type` | Source | Severity | Payload |
|---|---|---|---|
| `post_passed` | controller | info | — |
| `post_failed` | controller | error | `failed_subsystem` |
| `start_clean_signal_received` | controller | info | `origin` (`button`\|`app`\|`schedule`) |
| `dock_signal_received` | controller | info | `origin` (`button`\|`app`) |
| `bin_full` | cleaning | error | `fill_estimate_pct` |
| `sweeper_jam` | cleaning | error | `component` (`main`\|`side`), `motor_current_ma` |
| `cliff_fault` | navigation | error | `sensor` (`fl`\|`fr`\|`l`\|`r`) |
| `coverage_complete` | navigation | info | `coverage_pct`, `area_sqm` |
| `stuck` | drive | error | `duration_s` |
| `hardware_failure` | controller | error | `subsystem`, `detail` |
| `battery_low` | charging | info | `level_pct` |
| `charge_complete` | charging | info | `level_pct` |
| `dock_contact` | docking | info | `attempts` |
| `dock_not_found` | docking | error | `attempts`, `duration_s` |
| `session_started` | controller | info | `trigger` (`button`\|`app`\|`schedule`) |
| `cliff_detected` | navigation | info | `sensor` (`fl`\|`fr`\|`l`\|`r`) |
| `localization_lost` | navigation | warning | `last_known_zone` |
| `wheel_stall` | drive | warning | `wheel` (`left`\|`right`), `motor_current_ma` |
| `battery_temp_warning` | charging | warning | `temp_c` |
| `virtual_barrier_detected` | navigation | info | — |
| `button_pressed` | user_interaction | info | `button` (`clean`\|`home`) |
| `led` | user_interaction | info | `led_state` (`off`\|`running`\|`error`) |
| `speaker` | user_interaction | info | `sound` (`start`\|`error`) |
| `connection_lost` | connectivity | warning | — |
| `connection_restored` | connectivity | info | `buffered_count` |

#### Telemetry

Each hardware subsystem reports the state of its components every second, so that component health can be monitored continuously. This can be interpreted as an indicator of health for a subsystem. 

A health monitor on the controller would turn the telemetry into usable events for operation. 

| `event_type` | Source | Payload |
|---|---|---|
| `cleaning_telemetry` | cleaning | `vacuum_rpm`, `bin_fill_pct`, `sweeper_ma`, `side_brush_ma` |
| `navigation_telemetry` | navigation | `coverage_pct`, `localization_confidence` (0.0–1.0), `zone` |
| `drive_telemetry` | drive | `left_wheel_rpm`, `right_wheel_rpm`, `distance_m`, `heading_deg` |
| `charging_telemetry` | charging | `level_pct`, `charging` (bool), `temp_c`, `current_ma` |
| `docking_telemetry` | docking | `beacon_visible` (bool), `beacon_strength` |
| `connectivity_telemetry` | connectivity | `connected` (bool), `rssi_dbm` |
| `controller_telemetry` | controller | `state`, `uptime_s` |

Notes on validity:
- An event is invalid if the JSON is malformed or where the parameters do not match the event schema. 

Assumptions:
- A session, and therefore session_id, does not resume after a fault
- seq determines the order of events over a timestamp, where events occur simultaneously. 