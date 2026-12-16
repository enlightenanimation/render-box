# mesh.collision

Render Box operation · `op:mesh.collision`

Turns one mesh (.obj, .stl, .ply, .glb, .off; a Blender or Real2Sim export, a cad.build model.stl) into collision geometry MuJoCo can trust, in the graphics interpreter.

- Source: ops.py (OPS['mesh.collision'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: collision geometry, collision mesh, mesh.collision, 碰撞网格
- 'collision mesh' also names, in rank order: `skill:render-box-3d-game-ready-model-and-prop`, `skill:render-box-sim-ready-asset-preparation`

## Guidance

Turns one mesh (.obj, .stl, .ply, .glb, .off; a Blender or Real2Sim export, a cad.build model.stl) into collision geometry MuJoCo can trust, in the graphics interpreter. One way each step: trimesh (MIT) reads it, applies scale (0.001 turns millimetres into MuJoCo's metres), merges seams, drops degenerate faces and fills simple holes; manifold3d (Apache-2.0) unites its bodies into one closed solid (out/repaired.obj); CoACD (MIT) splits that solid into convex hulls at the concavity threshold (default 0.05; lower is tighter and makes more hulls), at most max_hulls, with a fixed seed (the same mesh and params give the same hulls on one architecture; amd64 and arm64 differ slightly). Writes out/hulls/hull_NNN.obj, out/collision.xml (one free body named part, a mesh geom per hull, meshdir hulls: load it, or copy its asset and geom lines into your MJCF), out/facts.json (render.collision_facts.v1) and out/metrics.json, judged: watertight, convex (every hull convex, closed, positive volume; no more than max_hulls) and coverage (at most coverage_tolerance, default 0.01, of the solid outside every hull, by 20,000 seeded samples using rtree's index) are blockers; contact is a blocker too: MuJoCo 4.1 loads the hulls and drops the part onto a floor for 2 s, which must stay finite, not fall through and sink less than a tenth of its size; excess (hull volume outside the solid above excess_tolerance, default 0.1, of it) and settled (still moving after the drop) are warnings. A mesh that cannot be read fails the call MESH_UNREADABLE, one with no triangles MESH_EMPTY, a non-finite coordinate MESH_NOT_FINITE, more than a million triangles MESH_TOO_LARGE (decimate it), and one whose holes stay open MESH_NOT_WATERTIGHT (close it in Blender or rebuild it with cad.build). density (kg/m3, after scale) writes the solid's mass, centre of mass and principal inertia into out/collision.xml's body as an <inertial> and into facts.mass (volume, mass, the full tensor). primitives true also writes out/primitives.xml: the same body with one oriented box a hull (along the hull's principal axes; facts.primitives lists each box and the share of it the hull fills), the cheap collision a large scene can afford. Use it before physics.run, and before a robotics task export. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for one mesh made trustworthy MuJoCo collision. Not for many parts at once: use mesh.collision_set.

## Choice

- Best for: one mesh made trustworthy MuJoCo collision
- Not for: many parts at once
- Instead: `mesh.collision_set`
- Costs: cpu on cpu, start 45.0 s, 5 s per call (estimate)
- Limits: lower is tighter and makes more hulls), at most max_hulls, with a fixed seed (the same mesh and params give the same hulls on one architectu; no more than max_hulls) and coverage (at most coverage_tolerance, default 0; wall 900 s
- Evidence (best_for, row): ops.py OPS['mesh.collision'] guidance
- Evidence (costs, estimate): estimate from a GCE bench on 12-10, not the call's machine class: on 8 vCPU (amd64) and 4 vCPU (arm64) a box or overlapping bracket in 3 s, a 2,048-triangle tor
- Evidence (limits, row): ops.py OPS['mesh.collision'] params and guidance
- Evidence (instead, row): ops.py OPS['mesh.collision_set'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row mesh.collision: writes out/facts.json
- uses [Wavefront OBJ](../format/obj.md) (`format:obj`): ops.py row mesh.collision: writes out/repaired.obj
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row mesh.collision: its guidance names Blender
- uses [coacd](../tool/coacd.md) (`tool:coacd`): ops.py row mesh.collision: its guidance names coacd
- uses [manifold3d](../tool/manifold3d.md) (`tool:manifold3d`): ops.py row mesh.collision: its guidance names manifold3d
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row mesh.collision: its guidance names mujoco
- uses [rtree](../tool/rtree.md) (`tool:rtree`): ops.py row mesh.collision: its guidance names rtree
- uses [trimesh](../tool/trimesh.md) (`tool:trimesh`): ops.py row mesh.collision: its guidance names trimesh

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this
- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-sim-ready-asset-preparation](../skill/render-box-sim-ready-asset-preparation.md) (`skill:render-box-sim-ready-asset-preparation`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [CoACD paper and project](https://colin97.github.io/CoACD/) · Reviewed 2026-12-12 · mesh.collision uses CoACD and estimates coverage by sampling. For an independent check, compare its hulls with a single hull on the same occupancy grid and record hull count.
  **Limit** · Fix threshold, max_hulls and grid resolution. High overlap can hide a blocked opening. Test passage through it separately.
- [Manifold mesh boolean library](https://github.com/elalish/manifold) · Reviewed 2026-12-12 · mesh.collision uses Manifold to unite repaired components before convex decomposition. Confirm scale and inspect the repaired solid alongside coverage_tolerance and excess_tolerance.
  **Limit** · Simple repairs can change the shape. The operation refuses meshes that still enclose no valid volume. A solid union alone says nothing about hull fidelity.
- [CoACD author implementation and parameter descriptions](https://github.com/SarahWeiii/CoACD) · Reviewed 2026-12-12 · mesh.collision passes threshold and max_hulls to CoACD. Evaluate the generated hulls against both solid coverage and excess volume.
  **Limit** · The upstream tool also offers a real-metric mode. The worker does not expose that switch. Avoid treating its concavity threshold as metres.
