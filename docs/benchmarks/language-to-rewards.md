---
name: language-to-rewards
title: Language to Rewards
description: The model turns an instruction into cost terms for MuJoCo MPC, which then controls a quadruped or a dexterous arm in real time: 17 tasks, 90% solved against 50% for a code-as-policies baseline, by the abstract.
aliases: 
systems: rigid-bodies-and-contact, dexterous-hand, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: Apache-2.0 (code); Barkour and manipulator MJCF in repo, Apache-2.0 (assets); Apache-2.0 (data)
---
# Language to Rewards

## What it measures

The model turns an instruction into cost terms for MuJoCo MPC, which then controls a quadruped or a dexterous arm in real time: 17 tasks, 90% solved against 50% for a code-as-policies baseline, by the abstract. 159 stars, Apache-2.0.

- **Tasks:** 17
- **Success check:** human-rated task completion per trial
- **Observations:** state
- **Actions:** MPC over joint torques from model-written cost weights
- **Language instructions:** yes
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo with MuJoCo MPC
- **Scenes:** 2
- **Robots:** Barkour quadruped, dexterous manipulator arm
- **Definition files:** MJCF task files (mjpc/barkour/task_barkour.xml) plus a reward-coder prompt that emits calls setting cost terms
- **Assets come from:** hand-made

MJCF task files (`mjpc/barkour/task_barkour.xml`, `world.xml`) define residuals; `src/language_to_reward_2023/platforms/llm_prompt.py` has a motion describer and a reward coder that emits calls setting weights and targets. No training.

In-repo MJCF, Apache-2.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

*Native files*: MJCF throughout. The scene loads in `physics.run` today; the planner does not exist here.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/language-to-rewards/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

The 17 instructions reach the paper's success with MuJoCo MPC driving our copy of the scene.

## Sources

- Code: https://github.com/google-deepmind/language_to_reward_2023
- Paper: https://arxiv.org/abs/2306.08647
- Licence of code: Apache-2.0
- Licence of assets: Barkour and manipulator MJCF in repo, Apache-2.0
- Licence of data: Apache-2.0
- Files read: `mjpc/barkour/task_barkour.xml (tree)`; `src/language_to_reward_2023/platforms/llm_prompt.py (tree)`; `arXiv abstract`

## Not available yet

- No model-predictive controller as an operation (MuJoCo MPC is Apache-2.0).
- No residual or cost-term convention in exported tasks.

What it needs, in one line: Model-predictive controller as an operation, with cost terms a model can set

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
