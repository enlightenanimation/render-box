---
name: render-box-sim-ready-asset-preparation
description: Turn one object (a scan, a CAD part, a downloaded mesh) into an asset a simulator can use: true scale, collision hulls, mass, inertia, friction, and a drop test that passes. Use it for "make this mug graspable in simulation". Not for a whole robot, a whole scene, or fluid and structural meshing.
---

# Sim-ready asset preparation

Use it when a mesh or a CAD part has to become something a physics engine can trust: "make this scan droppable", "give this mug collision and mass", "prepare these 40 parts for the bin scene", "prepare this robot's links". The product is an asset folder: visual mesh, collision pieces, mass and inertia, friction, a body XML and a report.

Not for: the joints between parts (`render-box-robot-or-mechanism-model`), reconstructing the mesh from pictures (`render-box-real-to-sim-reconstruction-and-scene-capture`), placing assets (`render-box-scene-and-task-environment`), or soft things (*Soft bodies and elastic solids*).

## What done looks like

- **Collision is convex pieces or primitives**, at most 32 a body unless justified; volume within 5 percent of the solid (coverage and excess reported).
- **Mass, centre of mass and inertia** from a stated density; inertia physical.
- **Scale is metres**; the longest side is stated and plausible.
- **It rests**: dropped from 5 cm it settles within 2 s, penetration under 1 mm, no drift after.
- **Friction and material named**, not left at defaults silently.
- **Visual mesh kept apart** and light: under 50,000 triangles a body unless asked.

## Define the target first

Units and scale of the source; watertight or not; material and density (kg/m3) or a measured mass; whether hollow; how exact the contact must be (a peg needs 0.1 mm; a box of toys does not); the triangle budget for the visual; how many assets (one or a batch).

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Inspect**: `model.preview` (the picture and the bounding box) to catch scale and orientation.
2. **Collision**: `mesh.collision {mesh, scale, threshold, max_hulls}`. `threshold` 0.05 is the default; 0.02 to 0.03 for concave parts that must hold things (cups, brackets); `max_hulls` up to 128. It writes hulls, `collision.xml` (one free body), facts, metrics and runs a 2 s drop test.
3. **Mass and inertia**: a mesh collision operation *(to add)* gains `density` or `mass` and writes `<inertial>`. Today: `sandbox.run`'s row lists no trimesh, so use the closed forms (box m (ly2 + lz2) / 12; cylinder m r2 / 2 about its axis; sphere 2 m r2 / 5) or volume x density from `mesh.collision`'s facts, and write mass by hand in the body XML.
4. **Primitives where they fit**: boxes, cylinders and capsules for wheels, fingers and pegs; a mesh collision operation *(to add)* (foam for sphere sets).
5. **Visual**: decimate to budget; an asset simready operation *(to add)* writes the GLB convention above, friction and material (obj2mjcf's layout), and batches a folder.
6. **Prove**: `physics.run` drop and push; `physics.measure` with `measures: ["penetration", "contacts", "energy"]`.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (bounding size within 2 percent of the stated size; mass within 5 percent; a 0.1 m drop settles within 2 s) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the hull report; step 1000 of the drop test) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with sim-ready asset preparation"}`; `docs_list {q: "what number passes for sim-ready asset preparation"}`; `docs_list {q: "what should I do first on sim-ready asset preparation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/asset.json` (size, mass, material) · `src/drop.xml` · `assets/<the original mesh>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `mesh.collision {mesh: "assets/object.glb", scale: 0.001, max_hulls: 8}` as saved in the recipe; writes convex hulls and `collision.xml`; seconds.
**Judge.** Hull coverage and excess inside the operation's tolerances with at most 8 hulls. Then a drop test in `physics.run`, read with `physics.measure` at step 1000: penetration under 2 mm and speed under 1 cm/s. Look at `model.preview`: hulls follow the shape, no hull closes a handle or an opening. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 scale and axes — check: bounding size within 2 percent of the stated size, Z up · 2 collision hulls — check: coverage and excess inside tolerance at 8 hulls or fewer · 3 mass and inertia — check: mass within 5 percent; the drop settles in 2 s without jitter · 4 friction and material (lookup) — check: starts to slide on an incline at the angle the friction value predicts, within 2 degrees · 5 articulation or a family of variants (lookup) — check: the range sweep shows 0 limit violations; every variant passes rungs 1 to 3. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | per-link hulls <= 16; fingertip pads as boxes; self-collision pairs listed |
| Dexterous hand | core | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | fingertip hulls 3 to 5 or capsules; no snag on a 6 cm sphere |
| Bimanual and mobile manipulator | works | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | hull count a robot < 150; step time reported |
| Wheeled and tracked robot | core | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | wheels are cylinders; rolls 2 m without bounce > 1 mm |
| Custom mechanism, actuator and home-built robot | core | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | mass = volume x density within 5%; clearance kept after hulls |
| Humanoid | works | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | capsules or <= 8 hulls a link; feet as boxes |
| Quadruped and legged robot | works | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | feet as spheres; hulls <= 8 a link |
| Drone and aerial vehicle | works | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | frame as boxes; props excluded from collision |
| Road vehicle and driving | works | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | wheels as cylinders or ellipsoids; chassis <= 8 hulls |
| Rigid bodies and contact | core | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | coverage and excess within tolerance; settles in 2 s; penetration < 1 mm |
| Articulated objects and furniture | core | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | per-part hulls; drawer cavity stays open (1 cm sphere test) |
| Liquids | works | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | container watertight; signed distance available |
| Granular material and powders | works | mesh.collision writes no mass or inertia, no primitives, one mesh a call; no visual-mesh output | container holds 1 cm spheres; no leaks |

## Add complexity in this order

One convex hull → decomposition at default threshold → tuned threshold and hull count → mass from density → friction pairs → primitives for rolling or sliding parts → articulated asset (door, drawer: *Articulated objects and furniture*) → measured mass and fitted friction (`physics.fit`, `geom_friction`).

## Sub-kinds

Scanned object · CAD part · robot link batch · thin-walled container · generated asset · catalogue part (bd_warehouse gears, bearings, screws).

## How it is verified

`mesh.collision` metrics (coverage and excess inside tolerance; hull count) · its drop test passes · mass against density x volume within 5 percent · a second `physics.run`: the asset on a 15 degree slope slides or holds as its friction says (tan 15 = 0.27) · for a container, a 1 cm sphere dropped in stays in.

## Visual mesh convention

One GLB a body, named exactly as the MJCF body (`<body name>.glb`), in metres, Z up, origin at the body frame, so that a pose row (position and quaternion a body) places every mesh with no further transform. Materials stay in the GLB; collision never ships in it. A `visual.json` lists body name, file, and the geom offsets folded in. This is a convention of this skill; no operation writes it today.

## Benchmarks that exercise this

- **BOP** (6D pose): needs exact object meshes; pose error measures (VSD, MSSD, MSPD).
- **RoboCasa365**, **LIBERO**, **ManiSkill 3**, **BEHAVIOR-1K**: object sets with collision and mass already prepared; a prepared asset is judged only indirectly, by whether tasks stay solvable.
- **Infinigen articulated assets**: no check of its own.
No benchmark found scores collision quality directly. Our own numbers (coverage, excess, hull count, drop settle, slope slide) are the check; a request for one is in `bench/requests.md`.

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

CoACD, trimesh, Manifold, obj2mjcf, fast-simplification, foam, bd_warehouse, build123d, scene_synthesizer, mujoco_scanned_objects, NVIDIA PhysicalAI SimReady Materials (values, licence read), Open3D (watch).

## Not available yet

- Nothing in this skill has been run on Render Box; its numbers are starting values from published work.
- Operations the steps mark *(to add)* do not exist: mesh collision, asset simready. Until they do, follow the "Today" route of each step.

Common failures and their fixes are in `lessons.md`.
