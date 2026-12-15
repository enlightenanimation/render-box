---
name: dreureka
title: DrEureka
description: Eureka extended to sim-to-real: the model writes the reward and also the domain-randomisation ranges.
aliases: 
systems: rigid-bodies-and-contact, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); Unitree Go1 model, upstream licence (assets); MIT (data)
---
# DrEureka

## What it measures

Eureka extended to sim-to-real: the model writes the reward and also the domain-randomisation ranges. Quadruped forward locomotion and walking on a ball. 947 stars, MIT, RSS 2024.

- **Tasks:** 2
- **Success check:** real-robot distance and time on the ball; in simulation the task score
- **Observations:** proprioception
- **Actions:** joint targets
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym
- **Scenes:** 2
- **Robots:** Unitree Go1
- **Definition files:** reward code plus a domain-randomisation config (ranges for friction, mass, gains) written by the model from a reward-aware physics prior (dr_eureka/rapp.py)
- **Assets come from:** hand-made

`dr_eureka/prompts/initial_users/<task>.txt` gives the task; `dr_eureka/rapp.py` builds a reward-aware physics prior by testing a trained policy across ranges of each parameter; the model then writes ranges for friction, mass, gains and others as a config. Isaac Gym.

Unitree Go1 model.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Equivalent tasks.* Go1 from an open MJCF model; the physics prior is a `physics.batch` sweep over parameter rows, which exists today; randomisation written as instance forks.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/dreureka/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

The parameter sweep reproduces the paper's feasible ranges for three parameters on a fixed open policy.

## Sources

- Code: https://github.com/eureka-research/DrEureka
- Paper: https://arxiv.org/abs/2406.01967
- Licence of code: MIT
- Licence of assets: Unitree Go1 model, upstream licence
- Licence of data: MIT
- Files read: `dr_eureka/rapp.py (tree)`; `dr_eureka/prompts/initial_users/forward_locomotion.txt (tree)`; `arXiv abstract`

## Not available yet

- No trainer.
- No domain-randomisation spec as data.
- Isaac Gym task must be rebuilt on MuJoCo.

What it needs, in one line: GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU; Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
