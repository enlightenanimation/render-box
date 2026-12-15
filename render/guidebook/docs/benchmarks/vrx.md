---
name: vrx
title: Virtual RobotX (VRX)
description: The simulated RobotX competition (yearly since 2019): a WAM-V surface vessel does station keeping, wayfinding, landmark perception, acoustic tracking, wildlife avoidance and scan-dock-deliver under wind and waves.
aliases: marine surface competition, vrx
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); own SDF course, WAM-V model (assets); none (data)
---
# Virtual RobotX (VRX)

## What it measures

The simulated RobotX competition (yearly since 2019): a WAM-V surface vessel does station keeping, wayfinding, landmark perception, acoustic tracking, wildlife avoidance and scan-dock-deliver under wind and waves.

- **Tasks:** 6
- **Success check:** scoring plugins per task (station keeping, wayfinding, perception, acoustic, scan-dock-deliver) vrx_gz/src/*ScoringPlugin.cc
- **Observations:** cameras, lidar, GPS, IMU
- **Actions:** thruster commands
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Gazebo Sim (Harmonic)
- **Robots:** WAM-V USV
- **Definition files:** vrx_gz/worlds/*.sdf + scoring plugin params
- **Assets come from:** hand-made

One SDF world a task and trial in `vrx_gz/worlds/` and a scoring plugin a task in `vrx_gz/src/*ScoringPlugin.cc` (pose error over time, gates passed, correct dock); wave and wind parameters sit in the world file.

Own models and worlds; code Apache-2.0.

## Build it in Render Box

Verdict: **needs an engine**. needs an engine.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). SDF worlds are text and could be written by an agent; buoys and docks are `cad.build` parts. Running and scoring needs Gazebo Sim with the wave and buoyancy plugins.

## Checks

Run the VRX reference station-keeping controller on a generated world and compare pose error with the stock trial.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/osrf/vrx
- Paper: OCEANS 2019
- Licence of code: Apache-2.0
- Licence of assets: own SDF course, WAM-V model
- Licence of data: none
- Files read: `README`; `LICENSE`

## Not available yet

- No water: buoyancy, added mass, waves, sonar and acoustic sensors (engine, effort L; Stonefish (GPL-3.0), Gazebo Sim buoyancy and wave plugins).
- No SDF world writer or Gazebo Sim runner (format exporter, effort M; Gazebo Sim (Apache-2.0), sdformat).

What it needs, in one line: No water: buoyancy, added mass, waves, sonar and acoustic sensors; No SDF world writer or Gazebo Sim runner

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
