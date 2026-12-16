---
name: robocup-sim
title: RoboCup Soccer Simulation (2D/3D) and RoboCup@Home sim
description: The longest-running robot simulation competitions (since 1997): the 2D league on rcssserver, the 3D league with simulated Nao robots on SimSpark, and the humanoid virtual league on Webots.
aliases: long-running competition, robocup sim
systems: rigid-bodies-and-contact, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: LGPL-3.0 (code); league assets, GPL/LGPL (assets); none (data)
---
# RoboCup Soccer Simulation (2D/3D) and RoboCup@Home sim

## What it measures

The longest-running robot simulation competitions (since 1997): the 2D league on rcssserver, the 3D league with simulated Nao robots on SimSpark, and the humanoid virtual league on Webots.

- **Success check:** match score
- **Observations:** noisy vision percepts
- **Actions:** kick/dash/joint
- **Language instructions:** no
- **Demonstrations:** game logs

## Environment

- **Engine:** rcssserver (2D), SimSpark/ODE (3D), Webots (humanoid virtual league)
- **Robots:** Nao (3D), abstract players (2D)
- **Definition files:** server params + team binaries
- **Assets come from:** hand-made

Server parameter files and a network protocol; teams are binaries that connect as players. There is no task file beyond the match rules.

rcssserver LGPL; SimSpark GPL; league models open.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). A two-team humanoid match is one MuJoCo world with many policies; nothing today steps several agents' policies in one world.

## Checks

None proposed: results are match outcomes between teams.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/rcsoccersim/rcssserver
- Paper: robocup.org
- Licence of code: LGPL-3.0
- Licence of assets: league assets, GPL/LGPL
- Licence of data: none
- Files read: `README`; `COPYING.LESSER`

## Not available yet

- No multi-agent interface: several policies acting in one world each step (exporter, effort S; PettingZoo parallel API).
- Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run (scale, effort M; mujoco.rollout threads, MuJoCo Warp).
- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
