---
name: cloth-rope-and-thin-shells
title: Cloth, rope and thin shells
description: Bodies thin in one or two directions: fabric and garments, flags, tarpaulins, paper, membranes and inflatables; ropes, cables, wires, hoses, threads; and engineering shells such as tanks, panels and roofs.
aliases: cloth simulation, fabric drape, rope and cable, garment simulation, flag in wind, thin shell buckling, paper sheet, knot tying, deformable linear object, 布料仿真
---

# Cloth, rope and thin shells

Bodies thin in one or two directions: fabric and garments, flags, tarpaulins, paper, membranes and inflatables; ropes, cables, wires, hoses, threads; and engineering shells such as tanks, panels and roofs. Sub-kinds by what dominates: stretching (membranes), bending (paper, plates), contact and friction (garments, knots).

## Sub-kinds

### Garment on a moving body

- Solver: position-based or VBD cloth with a one-way animated collider.
- Decided by: thickness and contact margin mm, bending stiffness, substeps.
- Check: no crossing triangles; stretch under 3 %.

### Rope, cable and knots

- Solver: chain of rigid links (today) or Cosserat rod.
- Decided by: segment length, bending and twist stiffness, friction.
- Check: catenary sag; knot holds under a stated pull.

### Flag, sail and curtain in wind

- Solver: cloth with an aerodynamic load per triangle; true coupling needs a flow solver.
- Decided by: wind speed m/s, areal density, drag and lift coefficients.
- Check: flapping frequency scale U / L; mean drag.

### Thin shell buckling and paper

- Solver: shell finite elements (fem.solve) for numbers; stiff cloth preset for film.
- Decided by: thickness, Young modulus, imperfection size.
- Check: buckling load of a cylinder or plate against the classical value with a knock-down factor.

### Folding and manipulation (towel, bag)

- Solver: cloth with self-collision plus a gripper; benchmark-style goal shape.
- Decided by: friction, grasp points, bending stiffness.
- Check: covered area or corner distance to the goal.

## Representation

Cloth: a triangle mesh (OBJ, PLY, glTF) with area density, stretch, shear and bending stiffness, thickness; garments also carry sewing patterns (GarmentCode JSON). Rope: a polyline with radius, linear density, E and G. Shells: a mid-surface mesh with thickness, as CalculiX `.inp` shell elements or MJCF `flexcomp dim=2`. Caches out: PC2, Alembic, OBJ sequences, `rows.npz`.

## Engines

- **Today:** `physics.run` with MuJoCo `flexcomp` cloth and cable composites, coupled to robots (manipulation tasks). `hair.batch` for many pinned strands only. `blender.render` with Blender's cloth modifier for film.
- **Film only:** Blender cloth, NeDO, position-based solvers.

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Cloth as a thin shell with contact** (triangle mesh as a thin shell: membrane stretch and shear plus bending energy, thickness and area density, self-contact).

| Parameter | Typical |
|---|---|
| area density | 0.1 to 0.4 kg/m2 (cotton about 0.15, denim about 0.4) |
| stretch stiffness | 10 to 100 N/m per unit width, warp and weft differ |
| bending stiffness | 1e-6 to 1e-4 N m |
| thickness | 0.3 to 1 mm |
| friction cloth on cloth | 0.3 to 0.6 |
| edge length | 5 to 20 mm |

**Rope and cable as an elastic rod** (a rod: chain of segments with stretch, bend and twist stiffness from E, G and the cross-section; contact with itself and bodies).

| Parameter | Typical |
|---|---|
| rope diameter | 3 to 20 mm |
| effective Young's modulus (braided rope) | 0.05 to 2 GPa, far below the fibre's |
| linear density | 0.01 to 0.3 kg/m |
| segments | 40 to 200 per rope |
| bending stiffness E I | 1e-4 to 1e-1 N m2 |

**Engineering thin shell** (shell finite elements (MITC or Kirchhoff-Love) on a mid-surface mesh with real thickness, for engineering shells: tanks, roofs, panels, inflatables).

| Parameter | Typical |
|---|---|
| thickness / span | 1/20 to 1/1000 |
| steel E, nu | 200 GPa, 0.3 |
| aluminium E, nu | 70 GPa, 0.33 |
| elements across a curved edge | at least 16 |

## Define the target first

Cloth: the drape shape matches a reference (drape coefficient, or silhouette distance to a photo), no intersections, stretch under a stated percent, a fold or knot is achieved in a manipulation task. Rope: sag, tension at the supports in newtons, a knot or routing reached. Shell: deflection and stress under a load, buckling load factor, first natural frequency.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A `flexcomp` cloth loads and steps in the loader; each vertex is the body `<name>_<i>`, so a fold is a `distance` between two corner vertices and a held corner is a `connect` to a driven body.

## Verify

- **Cloth as a thin shell with contact** (engine: ZOZO contact solver or Newton VBD/Style3D on the L4 (to add); MuJoCo flexcomp dim 2 in physics.run today; Blender cloth for film). Cantilever bending-length test (the strip overhang at which the tip reaches 41.5 degrees, ASTM D1388) reproduces the bending stiffness that was set; a square draped on a disc gives a drape coefficient in the fabric's range; no intersections in the final mesh; stretch under 5%.
- **Rope and cable as an elastic rod** (engine: MuJoCo cable composite in physics.run today (plugin presence to verify); PyElastica for accuracy; hair.batch only for pinned strands). A rope hung from two points matches the catenary y = a cosh(x/a) within 1% of span; a clamped rod buckles at the Euler load pi^2 E I / (K L)^2; segment-count doubling changes sag under 1%.
- **Engineering thin shell** (engine: CalculiX S8R/S4 elements or FEniCSx (to add as fem.solve); no operation today). The shell obstacle course: Scordelis-Lo roof mid-edge deflection 0.3024, pinched cylinder 1.8248e-5, pinched hemisphere 0.0924 (MacNeal and Harder 1985); watch for locking as thickness falls.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Sag of a rope hung between two supports (catenary).

**Operation.** `physics.run`

**Set-up.** One MJCF file: 40 capsules joined by ball joints, total length 1.2 m, ends pinned 1.0 m apart at equal height, damping on, run to rest.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"rope_length_m": 1.2, "span_m": 1.0, "links": 40, "mass_kg": 0.12, "settle_time_s": 10, "timestep_s": 0.001}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| mid-span sag | 0.292 | m | 2 % | catenary: sinh(x)/x = 1.2 gives x = 1.0648, c = span / (2x) = 0.4696 m, sag = c (cosh x - 1) |
| support force, vertical, each end | 0.589 | N | 1 % | half the weight, 0.12 x 9.81 / 2 |

Also check: rest reached: kinetic energy under 1e-6 J; sag independent of rope mass within 1 %; sag changes under 1 % from 40 to 80 links.

## Common failures

- Bending stiffness given as a solver number with no units, so the fabric cannot be matched to a real one. Convert from the bending-length test.
- Cloth that stretches like rubber because iterations are too few (position-based) or stiffness was softened for stability.
- Self-intersection reported as success: always count intersections in the last frame.
- Mesh-dependent wrinkles: wrinkle wavelength follows the edge length unless the mesh is finer than the physical wavelength.
- Using a braided rope's fibre modulus (tens of GPa) as its bending modulus; ropes bend far more easily.
- Shell locking: thin shells on low-order elements come out too stiff.

## For film

**Cache.** Write one Alembic file, or one point array per frame (PC2 or .npy, float32, N x 3) for the Blender Mesh Cache modifier; vertex order and count never change after frame 0, and frame 0 is the pattern as modelled. Metres, z up, 24 or 30 fps stated in the receipt; the solver may substep but only whole frames are written. **Character.** The animated body comes in as the same kind of cache and is a one-way keyframed collider: it pushes the cloth, the cloth does not push it. Give it a contact margin of the cloth thickness (0.5 to 2 mm for film cloth, more for coarse meshes) and turn self-collision on for anything that folds. **Paper preset.** 0.08 kg/m2, bending 1e-3 to 1e-2 N m, stretch near rigid, low damping, so it creases instead of draping. **Wind.** Export the wind as a table of time, direction and speed (or a coarse vector grid) so hair, smoke and sound use the same gusts.

## Benchmarks

- **SoftGym** (2020; code BSD-3-Clause). Engine: NVIDIA FleX (PyFleX), closed-source binary core. Success check: particle-based metric per task (covered area, fluid fraction in cup, rope straightness) in softgym/envs/*_env.py compute_reward.
- **DEDO** (2021; code MIT). Engine: PyBullet (FEM soft body). Success check: distance of cloth feature vertices to goal region, dedo/envs/deform_env.py get_reward.
- **Deformable Ravens** (2021; code Apache-2.0). Engine: PyBullet. Success check: zone coverage / bead-in-zone fraction, ravens/tasks/*.py.
- **DaXBench** (2023; code Apache-2.0). Engine: JAX (own MPM + mass-spring cloth, differentiable, batched). Success check: per-task particle metric (IoU to goal) in daxbench/core/envs/*.
- **GarmentLab** (2024; code no SPDX licence detected by GitHub). Engine: Isaac Sim (PhysX FEM/PBD particles) licence-gated. Success check: per-task geometric check on particle positions (fold coverage, hang height).
- **DexGarmentLab** (2025; code no SPDX licence detected by GitHub). Engine: Isaac Sim 4.5 licence-gated. Success check: garment particle / keypoint geometric thresholds per task Env_Validation/*.py.
- **ThinShellLab** (2024; code no SPDX licence detected by GitHub). Engine: Taichi (differentiable thin-shell FEM + contact). Success check: task loss on sheet/object state.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Not available yet

Operations this sheet names that Render Box does not have: fem.solve, rod.run.

- **To add (cloth, both grades):** the ZOZO contact solver as the first cloth operation (non-penetration guaranteed); Newton's VBD and Style3D solvers through a widened Newton operation, the same engine as `particles.batch`.
- **To add (rope, engineering):** PyElastica as rod.run (not available yet); DisMech as an implicit alternative (GPL, separate process).
- **To add (shells, engineering):** CalculiX shell elements or FEniCSx through fem.solve (not available yet).

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| MuJoCo deformables (flex, flexcomp, cable) | both | FEM-like flex elements with constraint contact; cables as chained bodies with elasticity plugin | Apache-2.0 | cpu |
| Newton (solvers: implicit MPM, VBD, XPBD, Style3D, MuJoCo) | both | VBD, XPBD, implicit MPM, Featherstone, MuJoCo Warp | Apache-2.0 | l4 |
| PolyFEM + IPC Toolkit | engineering | FEM + IPC barrier contact, implicit | MIT (both) | cpu |
| PyElastica | engineering | discrete Cosserat rods, explicit symplectic integration | MIT | cpu |
| Warp finite elements and solvers (warp.fem) | both | FEM, MPM, XPBD, SPH kernels on GPU or CPU | Apache-2.0 | l4 |
| ZOZO contact solver (ppf-contact-solver) | both | cubic-barrier contact, GPU | Apache-2.0 | l4 |
| Blender cloth and soft body by script | film | mass-spring | GPL-2.0-or-later (inside Blender) | cpu |

## Not verified

- Fabric parameter ranges are textbook-order values, not measured (Kawabata data was not fetched).
- The shell benchmark values are from MacNeal and Harder 1985 as recalled.
- MuJoCo cable plugin availability on the hosted image.
- The ZOZO and Newton cloth records were reused from the VFX thread, not re-read.

## Sources

- https://github.com/Dhondtguido/CalculiX
- https://github.com/GazzolaLab/PyElastica
- https://github.com/NVIDIA/warp
- https://github.com/google-deepmind/mujoco
- https://github.com/newton-physics/newton
- https://github.com/polyfem/polyfem
- https://github.com/st-tech/ppf-contact-solver
- https://mujoco.readthedocs.io/en/stable/modeling.html

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/cloth.py` · check: `target.json` names the quantity, unit and tolerance, for example a 1 m sheet drapes over a 0.3 m sphere and settles within 2 s · search: "cloth and rope", "define the target", "cloth simulation"
2. **Write the smallest model** · ops `cloth.sim` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "cloth and rope representation", "rope"
3. **First test on trunk** · ops `cloth.sim` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the sheet settles with no self-penetration and stretch under the page's bound · search: "first test", "drape"
4. **Lay out the parts** · ops `cloth.sim` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `cloth.sim` · world `world_branch {world_id, name}` per part: `collider`, `garment`, `wind` · check: `collider` writes `src/parts/collider.py` (the bodies the cloth meets); `garment` writes `src/parts/garment.py` (the panels and their seams); `wind` writes `src/parts/wind.py` (wind and pinning); each runs alone with trunk's settings and touches nothing else · search: "garment panels", "self collision"
6. **Assemble by merge** · ops `cloth.sim` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "stretch"
7. **Sweep on branches** · ops `cloth.sim` · world `world_branch {world_id, name}` per value of bending stiffness (three values from Parameters above), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "bending stiffness"
8. **Verify** · ops `particles.batch`, `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "pinning"
9. **For film, then tag** · ops `cloth.drape`, `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "cloth and rope for film", "render cache"
### Assemble by merge
Merge collider, then garment, then wind: cloth is tested against fixed bodies before forces move it. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: stiffness and damping are the garment branch's; a pin both changed is `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of bending stiffness; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
