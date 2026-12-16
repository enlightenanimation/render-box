# Solve IK, motion plans and calibration as batched GPU optimisation

Method · `method:solve-ik-motion-plans-and-calibration-as-batched-gpu-optimisation`

Express inverse kinematics, trajectory planning, grasp synthesis and hand-eye calibration as cost terms over robot geometry and solve thousands of problems at once with interchangeable solvers (gradient descent, L-BFGS, iLQR, MPPI).

- Source: https://github.com/openrobokit/robokit/blob/057139f679c0a4608f5052403f5bee71a3956bd0/docs/concepts/optimization.md
- First published 2026-10-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/openrobokit/robokit)
- Also called: batched ik, gpu motion planning, hand eye calibration, mppi
- 'batched ik' also names, in rank order: `repo:openrobokit/robokit`

## When to use

Many kinematic or planning problems must be solved quickly, e.g. for data generation or MPC.

## Decide

Pick solver by problem: smooth offline plans with L-BFGS, online with MPPI; use collision spheres for speed; multi-candidate starts for non-convex problems.

## Inputs

Robot description, task targets, collision geometry.

## Method

Load robot and collision spheres; compose task terms; choose solver; batch problems; run; validate against ground-truth FK and Jacobians; benchmark against a reference planner.

## Expected artifact

Joint solutions or trajectories per problem.

## Check

Success rate and time compared with cuRobo in the IK and motion-plan benchmarks; FK and Jacobian ground-truth tests.

## Failure clue

Local minima without multi-start; collision spheres too coarse.

## Provenance

openrobokit/robokit examples/ik, motion_plan, opt, grasp, hand_eye_calibration, sim_mpc; docs/concepts/optimization.md

## Links

- part of [robokit](../repo/openrobokit--robokit.md) (`repo:openrobokit/robokit`): method:solve-ik-motion-plans-and-calibration-as-batched-gpu-optimisation provenance names 'openrobokit robokit'
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): read in openrobokit/robokit at 057139f679c0: docs/concepts/conventions.md names 'mujoco'

## Linked from

- [Robokit benchmarks against cuRobo and GMR](../verifier/robokit-benchmarks-against-curobo-and-gmr.md) (`verifier:robokit-benchmarks-against-curobo-and-gmr`) verifies this
