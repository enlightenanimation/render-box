# Record MuJoCo rollouts as qpos for a live browser simulator

Method · `method:record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator`

Run a controller on a MuJoCo model (Menagerie robots or own MJCF) and save the joint-position trajectory with the model, so a WebAssembly MuJoCo replays it live instead of a fixed video.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/mujoco/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: menagerie, mujoco rollout, mujoco wasm, qpos trajectory
- 'mujoco rollout' also names, in rank order: `method:step-and-identify-mujoco-models-in-python`

## When to use

A request ends in a simulation, rollout or policy.

## Decide

Convert torque motors to position servos (PD) for posing; track one body with the camera.

## Inputs

MJCF model or Menagerie name, a control function, duration.

## Method

Load the model; set servo gains; define ctrl(model,data,t) called before each step; record N seconds to rollout.qpos.json plus the model XML and an mp4; run the verdict; for learning use MJX or Playground.

## Expected artifact

out/rollout.qpos.json, model.xml, rollout.json, rollout.mp4.

## Check

Verdict passes; the robot stays upright or reaches the target over the recorded time.

## Failure clue

Robot collapsing from torque control, model and trajectory from different versions.

## Provenance

github.com/autonomous-ai/openharness store/agents/mujoco

## Links

- alternative to [physics.run](../op/physics.run.md) (`op:physics.run`): replays the recorded state in a live viewer
- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator provenance names 'autonomous ai openharness'
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): method:record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator summary names 'mujoco'
