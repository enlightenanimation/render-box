# Size static contact buffers for batched MuJoCo GPU rollouts

Method · `method:size-static-contact-buffers-for-batched-mujoco-gpu-rollouts`

Set up MJX (JAX) or MJWarp (CUDA) batch rollouts: put model/data on device, vmap or scan over worlds, and fix contact and constraint capacities up front so compilation is static and nothing overflows.

- Source: https://github.com/google-deepmind/mujoco/blob/241af7b8080906ff837d2e710216ec79b7dcd407/doc/skills/accelerated/SKILL.md
- First published 2021-08-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/google-deepmind/mujoco)
- Also called: batch rollout, mjx, mujoco warp, nconmax njmax, vmap scan

## When to use

Thousands of parallel worlds of one MuJoCo model for RL, search or differentiable fitting.

## Decide

Choose MJX for JAX differentiability and TPU, MJWarp for CUDA throughput; fix max contacts/constraints from a measured CPU run plus headroom.

## Inputs

MJCF model; number of worlds; horizon.

## Method

1) Measure contact/constraint counts on CPU over representative rollouts. 2) Set max_contact_points/max_geom_pairs (MJX) or nconmax/njmax (MJWarp) with headroom. 3) put_model/put_data to device. 4) vmap the step across worlds, lax.scan over time. 5) Cache XLA compilation. 6) Watch float32 precision on stiff models.

## Expected artifact

Batched state arrays over worlds and time.

## Check

No overflow warnings; spot-check a world against a CPU rollout.

## Failure clue

Silent contact drop when capacity is too small; recompilation every call from dynamic shapes.

## Provenance

google-deepmind/mujoco doc/skills/accelerated/SKILL.md

## Links

- part of [mujoco](../repo/google-deepmind--mujoco.md) (`repo:google-deepmind/mujoco`): method:size-static-contact-buffers-for-batched-mujoco-gpu-rollouts trigger names 'mujoco'
- uses [physics.batch](../op/physics.batch.md) (`op:physics.batch`): op:physics.batch summary names 'mujoco warp'
