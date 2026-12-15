---
name: render-box-real-to-sim-reconstruction-and-scene-capture
description: Turn film, photos or depth of a real place or object into a simulation a controller can act in: geometry that collides, bodies with mass and friction, joints that move, in metres and in the robot's frame. Use it for "make a simulation of my workbench from this video". Not for a world that only has to look right, fitting values of an existing model or building a robot model.
---

# Real-to-sim reconstruction and scene capture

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
   jointed bodies, the robot, and the solved cameras. `real2sim.mjcf` assembles the reconstructed parts into one
   MuJoCo scene and fits each moving part's joint from how it moved between captures; add the robot and cameras.
10. **Check.** `physics.run` 2 s at rest → `physics.measure` (drift, penetration). `blender.render`
    with passes from the world's cameras → `measure.xray`. Fix the worst object first.
11. **Pixels (if cameras matter).** `splat.train` in the same world; render robot-camera views from
    the splats while MuJoCo steps the collision scene.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (a known length within 2 percent; depth error under 1 cm; each object rests stable 2 s) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the reconstruction report; step 1000 of the settle test) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with real-to-sim reconstruction and scene capture"}`; `docs_list {q: "what number passes for real-to-sim reconstruction and scene capture"}`; `docs_list {q: "what should I do first on real-to-sim reconstruction and scene capture"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/capture.json` (cameras, tag size) · `src/scene.xml` · `assets/capture/<photos or video>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `real2sim.reconstruct {cameras, frames, voxel_m: 0.01, tag_size_m: 0.10}` as saved in the recipe; writes geometry, object pieces and a report with scale spread and depth error; minutes.
**Judge.** From the report: scale spread under 2 percent, depth error under 1 cm. Settle the scene in `physics.run` and read it with `physics.measure` at step 1000: penetration under 2 mm, every object under 1 cm/s. Look at the model over the photo from the first camera. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 camera solve and scale — check: the tag or a known length within 2 percent · 2 geometry of the static scene — check: depth error under 1 cm · 3 objects separated, each with collision hulls — check: each rests stable for 2 s · 4 poses fitted to references (lookup) — check: fitness above its floor; shift under 1 cm · 5 appearance: splat or textures (lookup) — check: a rendered view lines up with the photo at 3 marked points. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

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
