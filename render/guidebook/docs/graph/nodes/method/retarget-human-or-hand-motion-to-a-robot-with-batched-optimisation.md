# Retarget human or hand motion to a robot with batched optimisation

Method · `method:retarget-human-or-hand-motion-to-a-robot-with-batched-optimisation`

Map captured human body (SMPL-X) or hand (MANO) motion onto a humanoid or robot hand by solving per-frame optimisation with task terms (keypoint positions, contacts, joint limits, self-collision), online or offline, batched over many sequences.

- Source: https://github.com/openrobokit/robokit/blob/057139f679c0a4608f5052403f5bee71a3956bd0/docs/guide/humanoid_retargeting.md
- First published 2026-10-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/openrobokit/robokit)
- Also called: hand retargeting, humanoid retargeting, smplx to robot
- 'hand retargeting' also names, in rank order: `system:dexterous-hand`

## When to use

Motion capture must drive a humanoid or dexterous hand in simulation or animation.

## Decide

Online for live teleoperation, offline smooth solve for datasets; add collision and contact terms only where the motion needs them.

## Inputs

Human motion (SMPL-X/MANO), robot model, keypoint mapping.

## Method

Define keypoint correspondences and task terms; solve frame by frame warm-started (online) or whole sequence (offline); batch sequences on GPU; check contacts and collisions; export joint trajectories.

## Expected artifact

Robot joint trajectories per sequence.

## Check

Keypoint error, contact preservation and self-collision metrics in the retargeting benchmarks.

## Failure clue

Feet sliding or hands interpenetrating after retarget; joint limits violated.

## Provenance

openrobokit/robokit docs/guide/full_body_retargeting.md, hand_retargeting.md; examples/humanoid_retargeting, hand_retargeting

## Links

- part of [robokit](../repo/openrobokit--robokit.md) (`repo:openrobokit/robokit`): method:retarget-human-or-hand-motion-to-a-robot-with-batched-optimisation provenance names 'openrobokit robokit'

## Linked from

- [Robokit benchmarks against cuRobo and GMR](../verifier/robokit-benchmarks-against-curobo-and-gmr.md) (`verifier:robokit-benchmarks-against-curobo-and-gmr`) verifies this
