# assembly.mjcf

Render Box operation · `op:assembly.mjcf`

Turns a CAD assembly into an MJCF model that keeps its closed loops (four-bars, parallel grippers, linkage legs, home-built mechanisms).

- Source: ops.py (OPS['assembly.mjcf'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: CAD assembly to MJCF, assembly.mjcf, closed loop linkage, four-bar, 装配体转物理模型, 闭链机构

## Guidance

Turns a CAD assembly into an MJCF model that keeps its closed loops (four-bars, parallel grippers, linkage legs, home-built mechanisms). assembly is a render.assembly.v1 .json: parts [{name, pos, quat [w, x, y, z], fixed (exactly one part), mass, geom {type box, sphere, capsule, cylinder or mesh, size, fromto, mesh file}}] at their assembled pose in world metres, joints [{name, type hinge, slide, ball or fixed, parent, child, anchor (world point), axis, range, damping}], couplings [{joint, follows, ratio, offset}], tendons [{name, joints [{joint, coef}]}] and actuators [{joint or tendon, kind position or motor, kp, gear, ctrlrange}]; span_m (0.05) spaces a loop hinge's two points. A breadth-first tree from the fixed part carries the bodies; each joint it does not use closes a loop as equality constraints (a hinge as two connect points on its axis, a ball as one, a fixed joint as a weld, at solref [0.004, 1]); couplings become joint equalities and tendons fixed tendons; loop pairs are excluded from contact. A ball is never a tree joint and a slide never closes a loop. drive names a free joint, drive_range its sweep and steps (50) the samples: the loops are solved at each step and every joint's path goes to out/sweep.json. Measures: parts, joints, tree_joints, loops, couplings, mobility (free tree joints less the rank of the loop constraints at the CAD pose), cad_closure_m and, with a sweep, max_closure_m, unsolved_steps and each joint's q range; verdict pass needs the loops closed at the CAD pose and on every sweep step within tolerance_m (1e-6). Writes out/model.xml for physics.run, physics.compose or the page kit's MuJoCo, out/rows.npz, out/measures.json and out/report.json. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for CAD assemblies with closed loops (four-bars, grippers) as MJCF. Not for open chains from part meshes: use physics.assemble.

## Choice

- Best for: CAD assemblies with closed loops (four-bars, grippers) as MJCF
- Not for: open chains from part meshes
- Instead: `physics.assemble`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['assembly.mjcf'] guidance
- Evidence (costs, estimate): design estimate: a spanning tree and a few Gauss-Newton steps a sweep sample
- Evidence (limits, row): ops.py OPS['assembly.mjcf'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.assemble'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row assembly.mjcf: writes out/measures.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row assembly.mjcf: its guidance names mujoco

## Linked from

- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo XML reference: equality](https://mujoco.readthedocs.io/en/stable/XMLreference.html#equality) · Reviewed 2026-12-14 · assembly.mjcf closes each loop the spanning tree leaves with the connect and weld equality constraints this page defines, and couples joints with its joint equality's polynomial.
  **Limit** · Equality constraints are soft (solref, solimp): a stiff loop under large forces drifts a little; tighten solref or check max_closure_m in physics.run's own measures.
