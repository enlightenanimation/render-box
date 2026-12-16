---
name: robochallenge
title: RoboChallenge (Table30)
description: An online real-robot test (2025): 30 tabletop tasks on UR5, Franka, ARX5 and ALOHA machines, users serve a policy remotely, and results are success rate and a progress score.
aliases: online real-robot evaluation, robochallenge
systems: rigid-bodies-and-contact, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (NOASSERTION) (code); real (assets); task demos on HF (data)
---
# RoboChallenge (Table30)

## What it measures

An online real-robot test (2025): 30 tabletop tasks on UR5, Franka, ARX5 and ALOHA machines, users serve a policy remotely, and results are success rate and a progress score.

- **Tasks:** 30
- **Success check:** human-scored success + progress score
- **Observations:** RGB, state
- **Actions:** joint / ee
- **Language instructions:** yes
- **Demonstrations:** ~1000 episodes per task

## Environment

- **Engine:** real robots; no simulator
- **Robots:** UR5, Franka, ARX5, ALOHA
- **Definition files:** remote inference API
- **Assets come from:** real

No environment files; task demonstrations (about a thousand episodes a task) are on Hugging Face and the inference client is in the repository.

Demonstration data open; no recognised code licence.

## Build it in Render Box

Verdict: **blocked**. blocked.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). As RoboArena.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/robochallenge/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

None in simulation.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/RoboChallenge/RoboChallengeInference
- Paper: arxiv:2510.17950
- Licence of code: no SPDX licence detected by GitHub (NOASSERTION)
- Licence of assets: real
- Licence of data: task demos on HF
- Files read: `README`; `LICENSE`

## Not available yet

- Scores come from real robots; only a simulated twin can be produced (verifier, effort L; real2sim.* and splat.train twins, scored as SimplerEnv does).

What it needs, in one line: Scores come from real robots; only a simulated twin can be produced

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
