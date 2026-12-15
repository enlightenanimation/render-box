# Transfer a policy between physics backends with one joint order

Method · `method:transfer-a-policy-between-physics-backends-with-one-joint-order`

Move a trained policy between PhysX and Newton MJWarp: keep one MDP, fix one joint and body ordering for training and replay, and match drives such as mimic joints.

- Source: https://github.com/isaac-sim/IsaacLab/blob/be13d848242455cd209316a9018a2d5e485bced7/skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md
- First published 2022-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/isaac-sim/IsaacLab)
- Also called: backend presets, mjwarp, physx to newton, policy transfer, sim to sim

## When to use

A policy trained in one physics engine must run in another, or a task needs backend variants.

## Decide

If policy-facing MDP terms differ between backends, treat it as a different task and retrain.

## Inputs

Task with backend presets, checkpoint, asset tuned for both solvers.

## Method

Resolve backend alternatives from the preset config without altering observations or actions; set joint and body ordering explicitly for training and every replay; drive the leader of mimic joints and zero the follower gains where one engine applies both; prepare assets (inertia, friction, armature, damping, solver profile); add transfer-oriented randomization; evaluate all four train/replay pairs.

## Expected artifact

A policy that succeeds in both engines with a recorded ordering convention.

## Check

Cross-backend replay success rates for PP, PN, NN, NP; parity tests of actions and events.

## Failure clue

Each joint receives another joint's observation (ordering mismatch); double PD force on mimic fingers.

## Provenance

isaac-sim/IsaacLab skills/user/isaaclab-transferring-policies-sim-to-sim/SKILL.md; prepare-assets-for-newton; select-backends; use-presets

## Links

- part of [Isaac Lab](../repo/isaac-sim--isaaclab.md) (`repo:isaac-sim/isaaclab`): method:transfer-a-policy-between-physics-backends-with-one-joint-order provenance names 'isaac sim isaaclab'
- uses [Newton](../tool/newton-physics.md) (`tool:newton-physics`): method:transfer-a-policy-between-physics-backends-with-one-joint-order summary names 'newton'
- uses [NVIDIA PhysX](../tool/physx.md) (`tool:physx`): method:transfer-a-policy-between-physics-backends-with-one-joint-order summary names 'physx'
