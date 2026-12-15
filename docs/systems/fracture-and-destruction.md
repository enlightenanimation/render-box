---
name: fracture-and-destruction
title: Fracture and destruction
description: Things that break: brittle fracture of glass, ceramic and concrete; ductile tearing of metal and plastic; collapse and demolition of buildings; impact and penetration; fragmentation; tearing of cloth and soft material. Two different jobs share the column: predicting whether and where something breaks (engineering), and showing it break convincingly (film).
aliases: shatter simulation, breaking glass, crack propagation, building collapse, demolition simulation, Voronoi fracture, brittle fracture, debris, 破碎仿真
---

# Fracture and destruction

Things that break: brittle fracture of glass, ceramic and concrete; ductile tearing of metal and plastic; collapse and demolition of buildings; impact and penetration; fragmentation; tearing of cloth and soft material. Two different jobs share the column: predicting whether and where something breaks (engineering), and showing it break convincingly (film).

## Sub-kinds

### Crack growth in a brittle part

- Solver: phase-field or cohesive finite elements.
- Decided by: G_c, length scale, mesh size.
- Check: notched tension load curve; handbook stress intensity.

### Impact and dynamic fracture

- Solver: explicit dynamics or peridynamics.
- Decided by: impact speed, wave speed, time step.
- Check: Kalthoff-Winkler crack angle near 70 degrees.

### Pre-fractured rigid destruction for film

- Solver: Voronoi pattern plus rigid pieces with breakable welds.
- Decided by: piece count, weld strength, impact energy.
- Check: mass conserved; pieces at rest at the end.

### Collapse of a structure

- Solver: rigid blocks with frictional contact, or applied-element style models.
- Decided by: joint strength, friction, trigger.
- Check: which members fail first against a hand load path.

## Representation

Film: a mesh pre-cut into Voronoi shards with rigid bodies and breakable constraints (`.blend`). Engineering: a finite-element mesh with a damage field, peridynamic points with bonds, or bonded discrete elements; material by toughness G_c or K_Ic, strength, E and density. Output: crack surfaces, fragment list with masses and velocities, load against displacement.

## Engines

- **Today:** film only. `blender.render` with the Cell Fracture extension and the rigid body world; `physics.control` with MuJoCo welds that a controller releases at a force threshold; `foley.events` can sound the impacts.
- **Today, a screening answer:** no solver, but a hand calculation in `sandbox.run` (stress intensity K = Y sigma sqrt(pi a) against toughness).
- **Refused or unread:** Breaking Good (non-commercial), OpenRadioss (licence unread, believed AGPL).

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Pre-fractured rigid pieces (film)** (the body cut in advance into Voronoi pieces held by constraints that break at a force or impulse threshold; pieces are rigid).

| Parameter | Typical |
|---|---|
| pieces | 20 to 2,000 |
| constraint breaking threshold | tuned per shot |
| piece density (concrete, glass) | 2,400 / 2,500 kg/m3 |
| restitution | 0 to 0.2 |
| substeps | 10 or more |

**Brittle fracture by phase field** (a damage field between 0 and 1 smeared over a length l on a finite-element mesh; cracks start and branch where energy release reaches the toughness G_c).

| Parameter | Typical |
|---|---|
| fracture toughness G_c (glass / steel / concrete) | about 8 / 1e4 to 1e5 / 100 J/m2 |
| length scale l | 1/50 to 1/200 of the part; mesh size l/2 or finer |
| E, nu | the material's |
| load step | 1e-5 to 1e-6 of the size near peak |

**Dynamic fracture by peridynamics or bonded particles** (points joined by bonds within a horizon (peridynamics) or grains glued by breakable bonds (bonded DEM); a crack is a surface of broken bonds).

| Parameter | Typical |
|---|---|
| horizon | 3 to 4 point spacings |
| critical bond stretch | from G_c: s_c = sqrt(5 G_c / (9 K horizon)) in 3D |
| point spacing | 1/100 of the part |
| time step | explicit, about 1e-8 to 1e-7 s for small parts |

## Define the target first

Engineering: failure load or impact energy to break, crack path, time to failure, fragment size distribution, a safety factor against fracture. Film: the break starts at the impact point, fragment sizes fall off with distance, pieces conserve momentum. Say which of the two the job is before choosing the engine.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

- **Pre-fractured rigid pieces:** `mesh.fracture` cuts a box or a convex .obj into Voronoi pieces (seeds clustered at `impact`), writes each piece as an .obj and a MuJoCo model of free bodies with an optional thrown sphere; run it with `physics.run` or `physics.batch` (rows over seeds) and read piece travel with `physics.measure`. It picks the pieces; it does not predict a crack path.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## Verify

- **Pre-fractured rigid pieces (film)** (engine: Blender Cell Fracture and rigid body world through blender.render; MuJoCo with weld constraints released by a controller in physics.control). Not a prediction of where it breaks. Check momentum and mass of the fragments, no interpenetration, and say in the report that the pattern was authored.
- **Brittle fracture by phase field** (engine: FEniCSx or MOOSE phase-field (to add through fem.solve); none today). Single-edge-notched tension square (Miehe 2010 set-up): peak force and displacement at failure against the published curve; crack path straight; energy dissipated equals G_c times crack area within 10%; result stable when l and mesh are refined together.
- **Dynamic fracture by peridynamics or bonded particles** (engine: Peridigm or PeriLab, Yade for bonded DEM (wave 3); none today). Kalthoff-Winkler plate impact: the crack leaves the notch at about 70 degrees; Brazilian disc splits along the load line at sigma_t = 2 P / (pi D t); crack speed below the Rayleigh wave speed.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Stress intensity of a centre crack in a plate under tension.

**Operation.** `sandbox.run`

**Set-up.** A NumPy plane-stress finite-element script: plate 0.2 m wide, 0.4 m high, crack of half length 0.01 m at the centre, quarter model with refined elements at the tip; K from the crack-opening displacement.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"stress_Pa": 1000000.0, "half_crack_m": 0.01, "width_m": 0.2, "young_Pa": 70000000000.0, "poisson": 0.3, "tip_element_m": 0.0005}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| mode I stress intensity | 0.1818 | MPa m^0.5 | 5 % | K = sigma sqrt(pi a) sqrt(sec(pi a / W)) = 1 x 0.17725 x 1.0254 (handbook finite-width correction) |

Also check: K scales linearly with stress; K changes under 3 % when the tip element is halved; crack faces open and do not overlap.

## Common failures

- A drawn Voronoi pattern offered as a prediction of the crack path.
- Crack paths that follow the mesh lines (element deletion, cohesive elements on a coarse mesh).
- Phase-field length scale treated as a free numerical knob although it sets the strength.
- Mesh coarser than half the length scale: the crack energy is overestimated.
- Rigid shards that never break again, giving unrealistically large fragments.
- Explosive separation because pieces start interpenetrating.

## For film

Keep the pattern step apart from the dynamics: first cut the mesh into pieces from a seed and an impact point (piece count, smaller near the hit) and save that as its own file, then run the pieces. Pieces go out as rigid transforms per frame (fixed list of pieces), dust as OpenVDB with its voxel size, and each break as an event (time, position, energy) for sound.

## Benchmarks

- **Physion / Physion++** (2021; code MIT). Engine: ThreeDWorld (Unity, PhysX/Flex). Success check: accuracy vs ground truth and human judgements.

No catalogued benchmark scores a crack path or a failure load. Physion only asks whether objects will touch or fall; it is listed as the nearest neighbour.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Not available yet

Operations this sheet names that Render Box does not have: fem.solve.

- **To add (engineering):** phase-field fracture as a recipe on FEniCSx through fem.solve (not available yet); PeriLab or Peridigm for dynamic fracture; bonded DEM in Yade or Chrono for rock and concrete.
- **To add (between the two):** MPM with damage through Newton for tearing soft material.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| CalculiX | engineering | implicit and explicit finite elements | GPL-2.0 | cpu |
| FEniCSx (DOLFINx) | engineering | finite elements from symbolic weak forms (UFL), PETSc | LGPL-3.0 | cpu |
| Gmsh | engineering | Delaunay/frontal meshing on the OpenCASCADE kernel | GPL-2.0-or-later with a linking exception (per project site; | cpu |
| PolyFEM + IPC Toolkit | engineering | FEM + IPC barrier contact, implicit | MIT (both) | cpu |
| Project Chrono (pychrono) | engineering | multibody + DEM (penalty and complementarity) + FEA + SPH | BSD-3-Clause | cpu |
| PyVista | both | VTK post-processing | MIT | cpu |
| fTetWild | both | envelope-based tetrahedralisation | MPL-2.0 | cpu |
| meshio | engineering | format conversion | MIT | cpu |
| Blender Cell Fracture + rigid body world | film | pre-fractured rigid pieces with breakable constraints | GPL-3.0-or-later / GPL-2.0-or-later (inside Blender) | cpu |
| Phase-field fracture on FEniCSx or MOOSE | engineering | phase-field (AT1/AT2) staggered finite elements | LGPL-2.1 (MOOSE), LGPL-3.0 (FEniCSx) | cpu |

## Not verified

- No fracture engine was run or timed; all of this column's engineering route is unbuilt.
- Reference values (Kalthoff-Winkler 70 degrees, Miehe's notched tension curve, G_c values) are recalled from the literature.
- Bullet Constraints Builder, Yade and OpenRadioss were not read today.

## Sources

- https://extensions.blender.org/add-ons/cell-fracture/
- https://github.com/Dhondtguido/CalculiX
- https://github.com/FEniCS/dolfinx
- https://github.com/idaholab/moose
- https://github.com/nschloe/meshio
- https://github.com/peridigm/peridigm
- https://github.com/polyfem/polyfem
- https://github.com/projectchrono/chrono
- https://github.com/pyvista/pyvista
- https://github.com/wildmeshing/fTetWild
- https://gitlab.onelab.info/gmsh/gmsh

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/scene.py` · check: `target.json` names the quantity, unit and tolerance, for example the wall breaks into 20 to 60 pieces under a 5 m/s ball · search: "fracture", "define the target", "fracture"
2. **Write the smallest model** · ops `mesh.fracture` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "fracture representation", "destruction"
3. **First test on trunk** · ops `mesh.fracture`, `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the pieces fit back to the whole and fall with no penetration · search: "first test", "voronoi pieces"
4. **Lay out the parts** · ops `mesh.fracture` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `mesh.fracture`, `physics.run` · world `world_branch {world_id, name}` per part: `pieces`, `impact`, `debris` · check: `pieces` writes `src/parts/pieces.py` (the pre-fractured cells); `impact` writes `src/parts/impact.py` (the projectile and its speed); `debris` writes `src/parts/debris.py` (dust and small debris); each runs alone with trunk's settings and touches nothing else · search: "impact", "debris"
6. **Assemble by merge** · ops `mesh.fracture` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "rigid body break"
7. **Sweep on branches** · ops `mesh.fracture`, `physics.run` · world `world_branch {world_id, name}` per value of impact speed (3, 5, 8 m/s), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "impact speed"
8. **Verify** · ops `physics.measure`, `foley.events` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "wall"
9. **For film, then tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "fracture for film", "render cache"
### Assemble by merge
Merge pieces, then impact, then debris: the break is tested before what hits it, and dust follows the solve. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: cell count is the pieces branch's; impact speed the impact branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of impact speed; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
