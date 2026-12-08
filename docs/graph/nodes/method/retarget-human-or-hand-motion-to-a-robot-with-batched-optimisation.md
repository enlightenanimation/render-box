# Retarget human or hand motion to a robot with batched optimisation

Method · `method:retarget-human-or-hand-motion-to-a-robot-with-batched-optimisation`

Map captured human body (SMPL-X) or hand (MANO) motion onto a humanoid or robot hand by solving per-frame optimisation with task terms (keypoint positions, contacts, joint limits, self-collision), online or offline, batched over many sequences.

- Source: https://github.com/openrobokit/robokit/tree/main/docs/guide
- Also called: hand retargeting, humanoid retargeting, smplx to robot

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

- alternative to [Rigged result check: skeleton, weights, retarget](../verifier/rigged-result-skeleton-weights-retarget-check.md) (`verifier:rigged-result-skeleton-weights-retarget-check`): optimisation-based retargeting with contact and collision terms for robots
- part of [robokit](../repo/openrobokit--robokit.md) (`repo:openrobokit/robokit`)

## Linked from

- [Robokit benchmarks against cuRobo and GMR](../verifier/robokit-benchmarks-against-curobo-and-gmr.md) (`verifier:robokit-benchmarks-against-curobo-and-gmr`) verifies this
