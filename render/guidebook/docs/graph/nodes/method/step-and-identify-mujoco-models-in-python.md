# Step, batch and identify MuJoCo models in Python

Method · `method:step-and-identify-mujoco-models-in-python`

Run the MuJoCo Python lifecycle (spec, model, data), step loops, threaded CPU rollouts, and fit model parameters to data with the built-in minimizer and sysid tools.

- Source: https://github.com/google-deepmind/mujoco/blob/241af7b8080906ff837d2e710216ec79b7dcd407/doc/skills/python/SKILL.md
- First published 2021-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-deepmind/mujoco)
- Also called: mujoco python, mujoco.minimize, mujoco.rollout, sysid
- 'mujoco rollout' also names, in rank order: `method:record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator`

## When to use

A MuJoCo model must be run on CPU or tuned so its motion matches measurements.

## Decide

Use rollout/batch for many CPU runs; use sysid/minimize rather than hand finite differences.

## Inputs

Model, initial states, controls, measured trajectories.

## Method

1) Load model and data; reset to a keyframe. 2) Step with mj_step (or step1/step2 to inject controls). 3) For many runs use the threaded rollout. 4) For identification, define parameters and bounds, a residual from simulated vs measured sensors, and run the minimizer. 5) Check energy and sensor readings.

## Expected artifact

Trajectories and fitted parameters.

## Check

Residual drops; fitted model reproduces held-out data.

## Failure clue

Forgetting mj_forward after editing state; fitting without bounds.

## Provenance

google-deepmind/mujoco doc/skills/python/SKILL.md; python/mujoco/sysid/sysid.ipynb

## Links

- part of [mujoco](../repo/google-deepmind--mujoco.md) (`repo:google-deepmind/mujoco`): method:step-and-identify-mujoco-models-in-python summary names 'mujoco'
