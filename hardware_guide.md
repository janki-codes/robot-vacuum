# Hardware guide 

## Overview 
This guide provides information on the capabilities of the selected hardware representative: iRobot Roomba 965. 

This guide documents:
- [feature summary](#feature-summary)
- [physical components](#physical-components)

## Feature Summary 
Key features include:
  - iAdapt 2.0 / vSLAM navigation — a single upward-angled camera plus odometry
  - AeroForce cleaning — dual counter-rotating rubber extractors (not bristle brushes) and a separate side brush for edges.
  - Recharge and resume — returns to the Home Base mid-job, charges, resumes where it stopped.
  - Wi-Fi + iRobot Home app — scheduling, remote start, Clean Map reports after each job.
  - Full-bin detection, cliff sensors, bumper, dirt detect, IR docking beacons on the base

Common features unavailable on this device include:
  - Lidar for use  in low-light
  - Adaptable suction for a variety of surfaces
  - Mopping for hard surfaces 
  - Auto-empty at base
  - Obstacle recognition/avoidance 

## Subsystem overview 
The robot has 8 subsystems:
- cleaning: brushes, vacuum motor, filter (passive), acoustic sensor, bin full sensor
- navigation: camera, cliff sensors, optical sensor
- charging: battery, charge contacts, temperature sensor
- user interaction: 2 physical buttons (Home, Clean), speaker, LED
- connectivity: wifi
- docking: IR receiver (to home base), charge contacts, home base 
- drive: drive motor, wheels, caster wheel (passive)
- controller: microcontroller