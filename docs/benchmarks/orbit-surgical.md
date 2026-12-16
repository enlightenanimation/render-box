---
name: orbit-surgical
title: ORBIT-Surgical
description: Fourteen surgical tasks (ICRA 2024) for the dVRK and STAR robots on Isaac Lab with GPU-parallel RL and teleoperation: reach, lift needle, handover, peg transfer, suture needle through tissue phantom.
aliases: orbit surgical, surgical
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: no SPDX licence detected by GitHub (NOASSERTION) (code); dVRK + STAR USD (assets); none (data)
---
# ORBIT-Surgical

## What it measures

Fourteen surgical tasks (ICRA 2024) for the dVRK and STAR robots on Isaac Lab with GPU-parallel RL and teleoperation: reach, lift needle, handover, peg transfer, suture needle through tissue phantom.

- **Tasks:** 14
- **Success check:** manager-based termination terms per task
- **Observations:** state, RGB
- **Actions:** joint / ee
- **Language instructions:** no
- **Demonstrations:** teleop

## Environment

- **Engine:** Isaac Lab (licence-gated)
- **Robots:** dVRK PSM, STAR
- **Definition files:** source/extensions/orbit.surgical.tasks/**/config
- **Assets come from:** hand-made

Isaac Lab manager-based task configs under the repository's task extension: scene config (USD assets), observation, action, reward and termination term tables.

USD robot and tool models in the repository; runtime is Isaac Sim (NVIDIA licence). No recognised code licence on GitHub.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Same rigid tasks as SurRoL on MuJoCo; `physics.batch` gives the parallel worlds once it can take changing controls.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/orbit-surgical/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Train PPO on reach and lift and compare success, or run a scripted lift on 100 resets.

Read through `gh api` on 13 Dec 2026; nothing was run.

## Sources

- Code: https://github.com/orbit-surgical/orbit-surgical
- Paper: arxiv:2404.16027
- Licence of code: no SPDX licence detected by GitHub (NOASSERTION)
- Licence of assets: dVRK + STAR USD
- Licence of data: none
- Files read: `README`; `LICENCE`

## Not available yet

- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).
- Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run (scale, effort M; mujoco.rollout threads, MuJoCo Warp).
- No controller layer: operational-space, impedance or mocap end-effector control (engine, effort S; mink (in the image), robosuite controllers).

What it needs, in one line: No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class; Closed-loop rollouts at scale: physics.batch holds ctrl constant for the whole run

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
