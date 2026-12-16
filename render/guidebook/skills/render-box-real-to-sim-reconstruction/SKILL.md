---
name: render-box-real-to-sim-reconstruction
description: Turn film, photos or depth of a real place or object into a simulation a controller can act in: geometry that collides, bodies with mass and friction, joints that move, in metres and in the robot's frame. Use it for "make a simulation of my workbench from this video". Not for a world that only has to look right, fitting values of an existing model or building a robot model.
---

# Real-to-sim reconstruction

Use it when a person has film, photos or depth of a real place or object and wants a simulation a
robot (or any controller) can act in: geometry that collides, bodies with mass and friction, joints
that move, all in metres and in the robot's own coordinate frame.

Not for: a world that only has to look right (that is the `render-box-real2sim` loop, which
stops at a Blender scene measured against the film); fitting the values of a model that already
exists (see `render-box-system-identification-and-parameter-fitting`); building a robot model from CAD (the robot model work).

## What done looks like

| Target | Number | How it is read |
|---|---|---|
| Scale | within 2 % | a printed AprilTag of measured size, or two tape-measured lengths |
| Geometry | median surface error ≤ 1 cm, silhouette IoU ≥ 0.8 for each object | `measure.xray` |
| Collision | every body passes the drop test; hull excess ≤ 10 % | `mesh.collision` metrics |
| Rest | the assembled scene drifts < 1 cm and < 2° in 2 s with nothing pushing it | `physics.run` + `physics.measure` |
| Mass | each body within 20 % of a kitchen-scale reading, or marked "from material table" | stated per body |
| Joints | axis within 5° and 1 cm; limits within 5 % of the observed travel | model at state 2 against the state-2 cloud |
| Robot frame | camera-to-base spread ≤ 5 mm and 0.5° across pose subsets | hand-eye residual |

## Define the target first

Write down, before any call: what the robot will do in the scene (push, pick, open, drive through),
which objects it will touch (these need meshes, mass and friction), which only need to be obstacles
(these need a static collision shape), which move on joints, and which numbers above the task
actually needs. A navigation scene needs occupancy to 5 cm and no object masses; a pick needs the
object's shape to millimetres and its mass.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Capture.** A slow orbit with parallax, a printed AprilTag 36h11 of measured size flat on the
   support surface, lights on, nothing moving. For each jointed object: a second clip in its other
   state (open), tag still in view.
2. **Solve and measure.** `video.camera_solve` → `image.geometry` on 3 to 8 solved frames →
   `video.segment` / `image.segment` per object → `real2sim.reconstruct` with `tag_size_m`. Stop on
   `REAL2SIM_UNRELIABLE`. Save as world version 0.
3. **Surfaces.** *Today:* model each touched object in a Blender session against
   `reference/objects/<name>.ply`, or build it with `cad.build` from measured sizes, then
   `real2sim.fit_pose`. *With a mesh-from-photos operation (not built):* TSDF fusion of the aligned depth inside
   each mask, Poisson meshing, the unseen base capped on the fitted support plane.
4. **Background.** Floor, table and walls as planes or boxes fitted to `reference/points.ply`
   (RANSAC in `sandbox.run` today). Never a triangle soup for the floor.
5. **Collision.** `mesh.collision` per touched object (threshold 0.05; lower for objects that are
   grasped). Static obstacles keep one hull or a box.
6. **Physical properties.** Mass = watertight volume × density from a material table (state the
   material and a range, for example ABS 1,040 kg/m³, pine 500, steel 7,850, a filled drink can by
   its label). Friction from a pair table (wood on wood 0.25 to 0.5; rubber on dry surfaces 0.6 to
   1.0). Weigh what can be weighed. These are priors: `render-box-system-identification-and-parameter-fitting` tightens them.
7. **Joints.** For each jointed object: fit the body between the two states, then the moving part
   (`real2sim.fit_pose` twice). The relative transform is a screw: rotation above about 5° gives a
   hinge (axis direction and a point on it), near-zero rotation gives a slider. Limits are the two
   observed states. *With a joint-fitting operation (not built)* this is one call.
8. **Robot.** Take the robot from a model library (MuJoCo Menagerie through `robot_descriptions`),
   never from the scan. Place it by hand-eye calibration: 15 or more gripper poses with varied
   rotation, tag detections at each, AX = XB (*a robot-pose fitting operation (not built);* OpenCV's
   `calibrateHandEye` in `sandbox.run` today).
9. **Assemble.** One MJCF: planes, static obstacles, free bodies with their hulls and inertias,
   jointed bodies, the robot, and the solved cameras. *Scene assembly is hand-written today.*
10. **Check.** `physics.run` 2 s at rest → `physics.measure` (drift, penetration). `blender.render`
    with passes from the world's cameras → `measure.xray`. Fix the worst object first.
11. **Pixels (if cameras matter).** `splat.train` in the same world; render robot-camera views from
    the splats while MuJoCo steps the collision scene.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no mesh from depth, no scene file, no camera-to-base calibration | rendered depth vs film (median_abs_m <= 0.01 m), tag scale <= 2 %, hand-eye spread <= 5 mm and 0.5 deg |
| Rigid bodies and contact | core | no watertight mesh from depth (a mesh-from-photos operation (not built)), no mass/inertia from material, no scene MJCF | xray depth residual <= 1 cm, IoU >= 0.8; `mesh.collision` contact blocker; settle test: drift < 1 cm in 2 s |
| Articulated objects and furniture | core | no part split, no joint axis/type/limit estimation, no multi-body collision output | axis within 5 deg and 1 cm of a hand measurement; model at state 2 vs cloud: median <= 1 cm |

Also works: Dexterous hand, Bimanual and mobile manipulator, Wheeled and tracked robot, Custom mechanism and hardware design, Humanoid, Quadruped and legged robot, Drone and aerial vehicle, Road vehicle and driving. Rare: Boat and underwater vehicle, Soft and continuum robot, Cloth, rope and thin shells, Soft bodies and elastic solids, Liquids, Granular material and powders, Heat and diffusion, Structures under load, Waves, optics and fields, Crowds, traffic and agents, Human body and biomechanics. No fit: Smoke, gas and aerodynamics, Fracture and destruction, Molecules and particles, Orbits and many-body gravity.

## Add complexity in this order

Static planes and boxes → one free rigid object → several objects → mass and friction from tables →
one hinge or slider → the robot in frame → splat-rendered cameras → fitted dynamics (hand over to
`render-box-system-identification-and-parameter-fitting`) → deformables (not supported today).

## Sub-kinds

- **Tabletop manipulation scene:** steps 1 to 11; millimetre care on the grasped object.
- **Room for navigation:** steps 1, 2, 4, then occupancy from splats (*a collision-from-splat operation (not built)*).
- **Single object asset:** turntable-style orbit, steps 2, 3, 5, 6.
- **Articulated furniture:** two-state capture, step 7 is the work.
- **As-built check of hardware:** scan against CAD; report deviations, simulate the CAD.

## How it is verified

Against the film (`measure.xray`), against a tape measure and a scale (stated numbers), against
physics (rest test, drop test), and against the task: one scripted action (a push of known distance)
run in `physics.run` and compared with the same push filmed, through `measure.trajectory`.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: Open3D, CoACD, trimesh, manifold3d, Depth Anything 3, Brush, AprilTag, MuJoCo. To add (see
`toolkits/reconstruction-to-simulation.md`): Open3D TSDF/Poisson as a mesh-from-photos operation (not built), trimesh mass
properties in `mesh.collision`, OpenCV hand-eye, SplatTransform collision, TAPIR point tracks,
`robot_descriptions`. Refused with alternatives: 2DGS, SuGaR, FoundationPose, BundleSDF, VGGT,
DUSt3R, CoTracker, PartField, Isaac-based pipelines.

## Benchmarks that exercise this

Public benchmarks whose checks exercise this:

- **Real2SimLab**: delivered simulation programs re-scored offline by each source benchmark's own scorer. The closest whole-task test.
- **Real2Code**: articulated objects; the check is joint axis and position error (`eval_utils/joint_eval.py`). Exercises step 7 and a joint-fitting operation (not built).
- **SimplerEnv**: eight hand-built copies of real evaluation scenes; success flags per scene (grasped and lifted, drawer joint past a threshold). Shows what a finished scene must expose.
- **PolaRiS**: six scanned scenes with scripted predicates; runs on Isaac Sim, so it is a reference for the predicates only.
- **AlpaSim, HUGSIM, NeuroNCAP**: splat-reconstructed driving scenes scored on collision, off-road and progress; the navigation sub-kind (a collision-from-splat operation (not built)).
- **RoboUniverse-10K**: environments that must be resettable and verifiable; the bar for the assembled MJCF.

## Not available yet

No operation exists yet for these, which the text marks (not built): a mesh-from-photos operation; a joint-fitting
operation; a robot-pose fitting operation; a collision-from-splat operation. Where a step names one, take the route it
gives for today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `src/scene.xml` and the captures · check: the target is written first, for example a controller grasps the reconstructed mug as it would the real one; `world_files` lists every path the recipe names · search: "reconstruction", "real to sim"
2. **Segment and solve** · ops `video.segment`, `video.camera_solve` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: objects segmented, camera solved · search: "segment", "camera solve"
3. **Collision and mass** · ops `mesh.collision` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every body has hulls and a mass · search: "collision", "mass"
4. **Fit poses** · ops `real2sim.fit_pose` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: poses overlay the capture · search: "fit pose", "pose against capture"
5. **Lay out the parts on trunk** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `real2sim.fit_pose` · world `world_branch {world_id, name}` per part: `geometry`, `bodies`, `materials` · check: `geometry` writes `src/parts/geometry.xml` (static geometry); `bodies` writes `src/parts/bodies.xml` (movable bodies); `materials` writes `src/parts/materials.xml` (friction); each passes its own check alone · search: "scene capture", "reconstruction"
7. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge bodies"
8. **Branch and compare** · ops `real2sim.fit_pose` · world `world_branch {world_id, name}` per alternative (two reconstructions), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "capture"
9. **Verify** · ops `measure.xray`, `physics.measure` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of How it is verified above passes · search: "how it is verified", "verified"
10. **Finish and tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "reconstruction delivery", "simulation"
### Assemble by merge
Merge geometry, then bodies, then materials. Type the model `mjcf` in `world.types.json`: different bodies, joints and actuators from two branches both land; one attribute changed two ways is a clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a pose is the capture's: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two reconstructions) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
