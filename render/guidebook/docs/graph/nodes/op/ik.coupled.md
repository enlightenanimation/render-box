# ik.coupled

Render Box operation · `op:ik.coupled`

Inverse kinematics for coupled joints and closed loops: tendon fingers whose distal joint follows the middle one, linkage legs, parallel grippers.

- Source: ops.py (OPS['ik.coupled'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: closed chain IK, coupled joints IK, ik.coupled, tendon finger IK, 耦合关节逆解

## Guidance

Inverse kinematics for coupled joints and closed loops: tendon fingers whose distal joint follows the middle one, linkage legs, parallel grippers. assembly is assembly.mjcf's render.assembly.v1 .json with targets [{part, point (a world point on the part at the CAD pose), target [x, y, z] or path [[t, x, y, z]]}]. Only independent joints are solved (coupled joints follow their reference exactly), within joint ranges, with the loops held closed at loop_weight (30); hold lists joints kept at the CAD pose. Damped least squares (damping 1e-4, iterations 100) runs at each path time from the last answer. Measures: targets, samples, max_error_m, reached_share, coupling_error, free_joints, at_limit_end; verdict pass needs every sample within tolerance_m (0.001) and couplings exact. Writes out/references.json (render.joint_refs.v1: times and each joint's angles, the references for physics.control or a scripted grip), out/rows.npz, out/measures.json and out/report.json. Position targets only: no orientation goal, no collision avoidance (plan.motion plans around obstacles). State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for IK for coupled joints and closed loops. Not for retargeting mocap: use motion.retarget.

## Choice

- Best for: IK for coupled joints and closed loops
- Not for: retargeting mocap
- Instead: `motion.retarget`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['ik.coupled'] guidance
- Evidence (costs, estimate): design estimate: a few damped least-squares steps a target sample
- Evidence (limits, row): ops.py OPS['ik.coupled'] params and guidance
- Evidence (instead, row): ops.py OPS['motion.retarget'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row ik.coupled: writes out/references.json

## Linked from

- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Introduction to Inverse Kinematics with Jacobian Transpose, Pseudoinverse and Damped Least Squares methods](https://www.math.ucsd.edu/~sbuss/ResearchWeb/ikmethods/iksurvey.pdf) · Reviewed 2026-12-14 · ik.coupled solves joint angles by the damped least-squares step this survey describes, over the independent joints only.
  **Limit** · Damped least squares trades exactness near singularities for stability and can stop at a local answer; it plans no path around obstacles.
