---
name: roboarena
title: RoboArena
description: Distributed real-world evaluation of generalist policies (2025): evaluators at seven labs run pairwise A/B tests on DROID platforms on tasks of their choice, and a global ranking is fitted from preferences and progress scores.
aliases: distributed real-world evaluation
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); real scenes (assets); evaluation data open (data)
---
# RoboArena

## What it measures

Distributed real-world evaluation of generalist policies (2025): evaluators at seven labs run pairwise A/B tests on DROID platforms on tasks of their choice, and a global ranking is fitted from preferences and progress scores.

- **Success check:** human pairwise preference + progress score, Elo-style ranking
- **Observations:** RGB
- **Actions:** joint velocity / position
- **Language instructions:** yes
- **Demonstrations:** 4000+ eval episodes

## Environment

- **Engine:** real robots (DROID platform); no simulator
- **Robots:** Franka DROID
- **Definition files:** policy server API; no env files
- **Assets come from:** real

There are no environment files. A policy is served over a network API; an evaluation is a record of two policies, a language task, videos, progress and a preference.

Evaluation data released openly; code Apache-2.0.

## Build it in Render Box

Verdict: **blocked**. blocked.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Only a twin of an evaluator's station could be made, as PolaRiS does.

## Checks

Correlate twin rankings with the public leaderboard.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/robo-arena/roboarena
- Paper: arxiv:2506.18123
- Licence of code: MIT
- Licence of assets: real scenes
- Licence of data: evaluation data open
- Files read: `README`; `LICENSE`

## Not available yet

- Scores come from real robots; only a simulated twin can be produced (verifier, effort L; real2sim.* and splat.train twins, scored as SimplerEnv does).

What it needs, in one line: Scores come from real robots; only a simulated twin can be produced

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
