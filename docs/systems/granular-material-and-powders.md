---
name: granular-material-and-powders
title: Granular material and powders
description: Many solid grains acting together: sand, soil, gravel, grain and seeds, pills, powders, snow, regolith.
aliases: sand simulation, gravel pile, powder flow, discrete element method, DEM simulation, hopper discharge, angle of repose, grain pouring, soil and terrain, 颗粒仿真
---

# Granular material and powders

Many solid grains acting together: sand, soil, gravel, grain and seeds, pills, powders, snow, regolith. Sub-kinds: dry free-flowing, cohesive or wet, fine powders (air matters), deformable terrain under wheels and feet, grains moved by a robot (scooping, pouring, pushing).

## Sub-kinds

### Piles, hoppers and chutes

- Solver: discrete elements.
- Decided by: friction, rolling friction, orifice size against grain size (above 6).
- Check: Beverloo discharge; angle of repose.

### Tool and wheel in soil

- Solver: discrete elements with a moving rigid body, or a terramechanics formula first.
- Decided by: soil friction angle, cohesion, sinkage.
- Check: drawbar pull against slip; Bekker pressure and sinkage.

### Scooping and pouring by a robot

- Solver: small counts in the rigid-body engine today.
- Decided by: grain count, friction, scoop speed.
- Check: mass transferred against mass scooped.

### Fine and cohesive powder

- Solver: discrete elements with a cohesion law, coarse-grained.
- Decided by: Bond number, cohesion energy.
- Check: tapped density; avalanche angle.

### Large sand volumes for film

- Solver: continuum MPM sand.
- Decided by: friction angle, particle spacing.
- Check: run-out law of a column collapse; volume conserved.

## Representation

Discrete elements: per-grain position, velocity, radius or clump template (CSV, VTK, LAMMPS dump), container and tool as triangle meshes. Continuum: material points with a frictional plastic law (`rows.npz`, HDF5). Terrain: a height field with soil constants. Material given as grain size distribution, density, friction angle, restitution, cohesion.

## Engines

- **Today:** `physics.batch` or `physics.run` with a few thousand MuJoCo spheres (rigid contact, no rolling resistance); `particles.batch` runs Newton's MPM but exposes only water, so no sand yet.
- **Separate GPL programs, later:** LAMMPS granular, Yade, LIGGGHTS.

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Grains as discrete elements** (every grain a rigid sphere or clump with Hertz-Mindlin contact, friction, rolling resistance and restitution (discrete element method)).

| Parameter | Typical |
|---|---|
| grain diameter | 0.5 to 10 mm (often scaled up to save cost; say so) |
| density glass / sand | 2,500 / 2,650 kg/m3 |
| Young's modulus used | 1e7 to 1e9 Pa (softened to allow a larger step) |
| sliding friction | 0.3 to 0.7 |
| rolling friction | 0.01 to 0.3 |
| restitution | 0.3 to 0.9 |
| time step | under 20% of the Rayleigh time, about 1e-6 to 1e-5 s |

**Granular flow as material points** (a continuum of material points with a frictional plastic law (Drucker-Prager or Mohr-Coulomb): millions of grains as one material).

| Parameter | Typical |
|---|---|
| friction angle | 25 to 40 degrees |
| bulk density | 1,400 to 1,700 kg/m3 |
| Young's modulus | 1e6 to 1e8 Pa |
| cohesion | 0 for dry sand, 1 to 10 kPa damp |
| grid cell | 5 to 20 mm, 8 points per cell |

**Deformable terrain under wheels and feet** (a deformable-terrain height field that sinks and shears under a wheel or foot by Bekker-Wong pressure-sinkage laws (soil contact model)).

| Parameter | Typical |
|---|---|
| Bekker k_c, k_phi, n (dry sand) | about 1 kN/m^(n+1), 1,500 kN/m^(n+2), 1.1 |
| cohesion | about 1 kPa |
| friction angle | about 30 degrees |
| Janosi shear modulus | 10 to 25 mm |
| grid | 10 to 20 mm |

## Define the target first

Angle of repose in degrees; mass flow rate from an orifice in kg/s; run-out distance of a collapse; force or torque on a tool, wheel sinkage and drawbar pull; mixing index after N turns; mass transferred by a scoop within a stated tolerance.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## Verify

- **Grains as discrete elements** (engine: Chrono DEM-Engine on the L4 or Chrono on CPU (to add as granular.run); MuJoCo spheres in physics.batch for a few thousand grains today). Angle of repose of a poured heap within 2 degrees of the material's (dry sand 30 to 35); hopper discharge follows Beverloo, W = C rho_b sqrt(g) (D - k d)^2.5 with C about 0.58 and k about 1.5; a tall silo's floor pressure saturates (Janssen); energy never grows.
- **Granular flow as material points** (engine: Newton implicit MPM, the engine of particles.batch (sand parameters not exposed today); CB-Geo MPM as the reference code). Column collapse: final run-out against initial aspect ratio a follows (r - r0)/r0 about 1.24 a for a under 1.7 and about 1.6 sqrt(a) above (Lube 2004); the resting slope equals the friction angle; mass constant.
- **Deformable terrain under wheels and feet** (engine: Chrono SCM terrain (to add); a height-field with tuned friction in physics.run as a rough stand-in today). A plate pressed into the bed reproduces p = (k_c/b + k_phi) z^n; a single wheel test gives drawbar pull against slip of the right shape; compare with a DEM run of the same wheel at one slip value.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Collapse of a short column of spheres on a rough floor.

**Operation.** `physics.run`

**Set-up.** One MJCF file: 600 spheres of radius 5 mm settled in a cylinder of radius 50 mm (aspect ratio about 1), cylinder lifted away at t = 0.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"spheres": 600, "radius_m": 0.005, "density_kg_m3": 2500, "friction": 0.5, "cylinder_radius_m": 0.05, "timestep_s": 0.0005, "run_time_s": 3}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| run-out, (final radius - initial radius) / initial radius | 1.24 | ratio at aspect ratio 1 | 25 % | Lube and others 2004, run-out = 1.24 x aspect ratio below 1.7 (recalled; measured on sand, so equal spheres may run further) |
| final kinetic energy | 0 | J | under 1e-6 | pile at rest |

Also check: sphere count constant and none below the floor; pile is round: run-out the same within 10 % in four directions; run-out changes under 10 % when the time step is halved.

## Common failures

- Grains enlarged tenfold to save cost with no note; flow through small openings then jams or changes rate.
- Stiffness softened by orders of magnitude without checking that overlaps stay under about 1% of a radius.
- Spheres without rolling friction standing in for angular sand: the heap comes out too flat.
- A time step above the Rayleigh limit: energy grows and the bed 'boils'.
- Calibrating friction to one test (repose angle) and claiming the model for another (hopper flow) without a second check.
- MPM sand with numerical cohesion that lets vertical walls stand.

## For film

Write one array per film frame with position (N x 3) and radius (N) per grain, plus rotation when grains are not round, float32, metres, z up; Blender instances a grain mesh on the points. About 1e4 grains run on 16 cores inside a normal call; beyond 1e5 the shot needs the GPU route or the continuum sand model with a render-time grain texture.

## Benchmarks

- **DaXBench** (2023; code Apache-2.0). Engine: JAX (own MPM + mass-spring cloth, differentiable, batched). Success check: per-task particle metric (IoU to goal) in daxbench/core/envs/*.
- **RoboGen** (2023; code Apache-2.0). Engine: PyBullet in the released code (the paper names Genesis). Success check: per-substep reward functions the model writes against manipulation/gpt_reward_api.py; no fixed success predicate.

No catalogued benchmark scores a grain count, a pile angle or a discharge rate; the entries above only move soft or particle material to a goal shape.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### NVIDIA/warp/skills/warp-eval/SKILL.md (Apache-2.0 (repository licence))

- Teaches how to judge a proposed port of a particle or grain solver to Warp: correctness is a gate before speed; savings are measured on the real workload, never predicted from the shape of the code; "it can be written in Warp" is a hypothesis.
- Agent loop: judge and compare, for particles.batch v2 and any granular engine choice.
- Does not transfer: its report folder layout.

## Not available yet

Operations this sheet names that Render Box does not have: granular.run.

- **To add (engineering, discrete):** Chrono DEM-Engine on the L4 and Chrono on CPU as granular.run (not available yet).
- **To add (continuum, both grades):** expose Newton MPM's granular material (friction angle, cohesion, density) and mesh colliders in `particles.batch`; test it against CB-Geo MPM's published column collapse.
- **To add (terrain):** Chrono's soil contact model for wheels and legs.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| Chrono DEM-Engine | engineering | DEM, Hertz-Mindlin contact, one or two GPUs | BSD-3-Clause (licence file read) | l4 |
| Newton (solvers: implicit MPM, VBD, XPBD, Style3D, MuJoCo) | both | VBD, XPBD, implicit MPM, Featherstone, MuJoCo Warp | Apache-2.0 | l4 |
| Project Chrono (pychrono) | engineering | multibody + DEM (penalty and complementarity) + FEA + SPH | BSD-3-Clause | cpu |
| PyVista | both | VTK post-processing | MIT | cpu |
| meshio | engineering | format conversion | MIT | cpu |
| PySPH | engineering | SPH (WCSPH, TVF, EDAC, DPSPH) | BSD-3-Clause (licence file read) | cpu |

## Not verified

- Beverloo constants and the Lube collapse law are recalled from the literature.
- Bekker soil constants are order-of-magnitude values; real ones come from a bevameter test.
- No published timing was found for DEM-Engine version 3 on an L4-class card.
- Whether Newton's implicit MPM ships a Drucker-Prager law (believed so, not read today).

## Sources

- https://github.com/cb-geo/mpm
- https://github.com/newton-physics/newton
- https://github.com/nschloe/meshio
- https://github.com/projectchrono/DEM-Engine
- https://github.com/projectchrono/chrono
- https://github.com/pyvista/pyvista
- https://github.com/NVIDIA/warp (guide read, Apache-2.0 (repository licence))

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/grains.py` · check: `target.json` names the quantity, unit and tolerance, for example sand poured from 0.3 m forms a pile at 30 to 35 degrees · search: "granular material", "define the target", "granular"
2. **Write the smallest model** · ops `particles.batch` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "granular material representation", "sand pile"
3. **First test on trunk** · ops `particles.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the pile's angle of repose sits in the page's band · search: "first test", "angle of repose"
4. **Lay out the parts** · ops `particles.batch` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `particles.batch` · world `world_branch {world_id, name}` per part: `container`, `grains`, `tool` · check: `container` writes `src/parts/container.py` (walls and the pour spout); `grains` writes `src/parts/grains.py` (size, friction and count); `tool` writes `src/parts/tool.py` (the scoop or blade); each runs alone with trunk's settings and touches nothing else · search: "powder", "discrete elements"
6. **Assemble by merge** · ops `particles.batch` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "pour"
7. **Sweep on branches** · ops `particles.batch` · world `world_branch {world_id, name}` per value of grain friction (0.4, 0.5, 0.6), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "grain friction"
8. **Verify** · ops `physics.batch`, `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "MPM"
9. **For film, then tag** · ops `particles.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "granular material for film", "render cache"
### Assemble by merge
Merge container, then grains, then tool. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: grain friction is the grains branch's; the tool's path the tool branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of grain friction; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
