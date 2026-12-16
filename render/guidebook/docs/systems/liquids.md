---
name: liquids
title: Liquids
description: Liquids with a free surface or in pipes: pours and splashes, dam breaks, sloshing tanks, waves on structures, floods, droplets and jets, mixing and filling.
aliases: water simulation, fluid simulation, splash, pouring liquid, dam break, sloshing tank, free-surface flow, SPH water, FLIP fluid, viscous liquid, 液体仿真
---

# Liquids

Liquids with a free surface or in pipes: pours and splashes, dam breaks, sloshing tanks, waves on structures, floods, droplets and jets, mixing and filling. Sub-kinds: free-surface inertial flow, viscous and non-Newtonian flow (honey, paint, concrete), surface-tension flow (drops), shallow water over terrain, internal pipe flow (belongs with aerodynamics' solvers).

## Sub-kinds

### Dam break, sloshing and waves

- Solver: SPH or MPM particles; volume of fluid for wall pressure.
- Decided by: particle spacing, viscosity, tank size.
- Check: front position against Martin and Moyce; sloshing period against linear theory.

### Pouring and filling

- Solver: particles with an emitter and a container collider [walls proposed].
- Decided by: flow rate, nozzle area, viscosity.
- Check: volume in the container against volume emitted; fill time.

### Drops, jets and surface tension

- Solver: small-scale solver with surface tension.
- Decided by: surface tension N/m, contact angle, spacing 1 to 2 mm.
- Check: drop oscillation period; capillary length; jet break-up length scale.

### Viscous liquids (honey, paint, lava)

- Solver: implicit viscosity.
- Decided by: viscosity Pa s, temperature law.
- Check: coiling frequency or spreading radius against a similarity law.

### Floating and moving bodies

- Solver: two-way coupling of rigid bodies and liquid [proposed].
- Decided by: body density, moment of inertia.
- Check: floating depth by Archimedes; roll period.

## Representation

Mesh route: an OpenFOAM case folder (geometry as STL, dictionaries for mesh, properties, schemes) with a volume-fraction field. Particle route: particle positions and velocities (`rows.npz`, partio, VTK, DualSPHysics `.bi4`), bodies as STL or OBJ. Shallow water: a terrain raster and depth and momentum grids. For pictures: a surface mesh sequence (splashsurf) or an OpenVDB level set.

## Engines

- **Today:** `particles.batch` engine `mpm` (Newton implicit MPM, SI units, up to 4,000,000 particles and 256 rows on a GPU): a block of water dropped or thrown onto a ground plane. No container, inflow, bodies, gauges or surface. Engine `sph` is in example units. Blender Mantaflow through `blender.render` for film.

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Liquid as volume of fluid on a mesh** (free surface on a fixed mesh by volume of fluid: a fraction field marks water and air; Navier-Stokes with surface tension and turbulence model).

| Parameter | Typical |
|---|---|
| water density, viscosity | 998 kg/m3, 1.0e-3 Pa s |
| surface tension water-air | 0.072 N/m |
| cell size | 1/50 to 1/200 of the tank |
| max Courant number | 0.25 to 0.5 |
| gravity | 9.81 m/s2 |

**Liquid as particles** (particles carrying mass, velocity and pressure (SPH), or particles on a grid (FLIP, MPM); the surface is where particles end).

| Parameter | Typical |
|---|---|
| particle spacing | 2 to 25 mm (default 25 mm) |
| smoothing length | 1.2 to 2 spacings |
| speed of sound (weakly compressible) | 10 times the peak flow speed |
| kinematic viscosity water | 1e-6 m2/s |
| time step | 1/120 s implicit MPM; 1e-5 to 1e-4 s explicit SPH |
| particles | 1e4 to 4e6 |

**Shallow water on terrain** (depth-averaged water (shallow-water equations) on a 2D grid of terrain: floods, tsunamis, waves on a beach, far cheaper than 3D).

| Parameter | Typical |
|---|---|
| Manning roughness | 0.01 to 0.05 s/m^(1/3) |
| cell size | 0.1 to 100 m by scale |
| CFL number | 0.5 to 0.9 |
| dry tolerance | 1e-3 m |

## Define the target first

A front arrival time or wave height at a probe; peak pressure or force on a wall or body; volume delivered or spilled; fill time of a mould; sloshing frequency. For film: the splash reads well and volume does not visibly vanish, stated as an illustration.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## Verify

- **Liquid as volume of fluid on a mesh** (engine: OpenFOAM interFoam (to add as cfd.run); no operation today). Dam break: the front position against Martin and Moyce (1952) and the wall pressure gauges of the SPHERIC test 2 experiment; water volume conserved to 0.1%; a static tank holds hydrostatic pressure rho g h within 1%.
- **Liquid as particles** (engine: particles.batch today (mpm in SI units, sph in example units); DualSPHysics, PySPH or SPlisHSPlasH to add for validated cases and inflow, bodies and gauges). Same dam break as the mesh route; density variation under 1% (weakly compressible); a still tank stays still (no spurious currents above 1% of sqrt(g h)); halving the spacing moves the front arrival time under 3%.
- **Shallow water on terrain** (engine: Clawpack/GeoClaw (to add); a NumPy finite-volume scheme in sandbox.run for small cases today). 1D dam break against Stoker's analytic solution (bore speed and depth); mass conserved to round-off; a lake at rest stays at rest over uneven ground.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Collapse of a water block on a flat floor (dam break, both sides free).

**Operation.** `particles.batch` (engine mpm)

**Set-up.** One row: a block 0.3 m high, 0.3 m wide, 0.15 m deep, resting on the ground plane, released at t = 0.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"engine": "mpm", "block": [0.3, 0.15, 0.3], "height": 0.0, "spacing": 0.0075, "voxel_size": 0.015, "dt": 0.0005, "steps": 1200, "stride": 20, "viscosity": 0.001, "velocity": [0, 0, 0], "seed": 1}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| front speed between t = 0.15 s and 0.35 s | 2.4 to 3.43 | m/s | inside the band | upper bound 2 sqrt(g h) = 3.43 m/s (Ritter, ideal dry bed); experiments run at about 1.4 to 1.9 sqrt(g h) (Martin and Moyce, recalled) |
| particle count at the last frame | equal to the first | particles | exact | mass conservation |
| lowest particle height | >= 0 | m | one spacing | ground plane |

Also check: volume conserved; left and right fronts mirror each other within 5 %; front speed changes under 10 % when spacing is halved.

## Common failures

- Volume loss: FLIP and level-set solvers lose liquid, SPH gains or loses density near walls. Always report the volume at the start and the end.
- Weakly compressible SPH with a speed of sound set too low, giving a bouncy, compressible liquid.
- Pressure noise in SPH read as a physical signal; filter or use a density-diffusion scheme.
- Mixing example units with SI (the `sph` engine today).
- Resolution set by what renders nicely, not by what resolves the jet or film thickness.
- Surface tension forgotten at millimetre scale, or included at metre scale where it only costs time.

## For film

**Surface.** Particles are not renderable: reconstruct a surface each frame (a level set from particles, voxel size about half the particle spacing, then one smoothing pass) and write it as one OpenVDB grid or one mesh (Alembic, or OBJ per frame) per film frame at 24 or 30 fps, metres, z up; topology changes every frame, so there is no fixed vertex order and motion blur needs a velocity attribute. **Loop.** A loop needs a periodic driver (an emitter and a drain of equal rate, or a tank shaken with a whole number of periods) and a first-against-last check of the surface. **Small scale.** Drops and pours between 0.05 and 0.5 m need surface tension (0.072 N/m for water) and spacing of 1 to 2 mm, or they break into spray. **Emitters.** State position, opening area, speed in m/s and start and stop time; the receipt states the volume emitted so the reader can check it.

## Benchmarks

- **FluidLab** (2023; code no SPDX licence detected by GitHub). Engine: Taichi (FluidEngine: MPM/PBD/Stable Fluids, differentiable). Success check: task loss on particle distribution (e.g. latte art target, pouring) fluidlab/fluidengine/losses.
- **SoftGym** (2020; code BSD-3-Clause). Engine: NVIDIA FleX (PyFleX), closed-source binary core. Success check: particle-based metric per task (covered area, fluid fraction in cup, rope straightness) in softgym/envs/*_env.py compute_reward.
- **ARNOLD** (2023; code MIT). Engine: Isaac Sim (PhysX 5 with particle fluids). Success check: continuous goal state within tolerance held for 2 s (drawer 50% open, cup 75% filled): tasks/base_task.py and per-task checkers.
- **DaXBench** (2023; code Apache-2.0). Engine: JAX (own MPM + mass-spring cloth, differentiable, batched). Success check: per-task particle metric (IoU to goal) in daxbench/core/envs/*.
- **ThreeDWorld (TDW; Transport Challenge, TDW-MAT)** (2020; code BSD-2-Clause (Python API; the build is). Engine: Unity (PhysX; Obi for fluids and cloth; Flex earlier). Success check: per benchmark, e.g. counted objects inside the goal zone in transport challenge.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### MP-AI-20/mechanical-engineering-skills/skills/multiphase-cfd/SKILL.md (MIT)

- Teaches the choice to make: a sharp interface (dam break, sloshing, jets, waves) wants volume of fluid or a level set; a dispersed phase (bubbles, drops, particles) wants a two-fluid or particle-tracking model. Mixture density and viscosity are volume-weighted.
- Values: keep the interface Courant number low (about 0.25 to 0.5) and initialise the phase field explicitly before the first step.
- Agent loop: look up and write source for cfd.run with a free surface; particles.batch remains the film route.

### lzwei196/KISS-Knowledge-Infrastructure-for-Scientific-Simulation (DualSPHysics SKILL.md) (MIT)

- Teaches a run discipline for liquid.sph: a preflight step proves the binary and data are present and prints one machine-readable line before anything else; on failure the order is known error patterns, then the official documentation, then a shipped working example, then the fix. No stand-in model when the real one fails.
- Agent loop: before write source, and at judge.
- Does not transfer: the file contains instructions addressed to agents ("mandatory execution policy"); read as data, not followed.

## Not available yet

Operations this sheet names that Render Box does not have: cfd.run, liquid.sph.

- **To add (engineering, mesh):** OpenFOAM `interFoam` behind cfd.run (not available yet).
- **To add (engineering, particles):** DualSPHysics as liquid.sph (not available yet) (validated wave and sloshing cases, floating bodies), PySPH for scripted validation cases on 16 cores.
- **To add (both grades):** widen `particles.batch` with mesh colliders, emitters and probes; SPlisHSPlasH for viscosity and surface tension models; splashsurf for the surface.
- **To add (terrain floods):** Clawpack and GeoClaw.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| CoolProp + fluids + ht | engineering | equations of state and textbook correlations | MIT (all three) | cpu |
| DualSPHysics | engineering | weakly compressible SPH, CPU and CUDA | LGPL-2.1 | l4 |
| FEniCSx (DOLFINx) | engineering | finite elements from symbolic weak forms (UFL), PETSc | LGPL-3.0 | cpu |
| Gmsh | engineering | Delaunay/frontal meshing on the OpenCASCADE kernel | GPL-2.0-or-later with a linking exception (per project site; | cpu |
| Newton (solvers: implicit MPM, VBD, XPBD, Style3D, MuJoCo) | both | VBD, XPBD, implicit MPM, Featherstone, MuJoCo Warp | Apache-2.0 | l4 |
| OpenFOAM (Foundation line) | engineering | finite volume, unstructured mesh | GPL-3.0-or-later (licence file read) | cpu |
| Project Chrono (pychrono) | engineering | multibody + DEM (penalty and complementarity) + FEA + SPH | BSD-3-Clause | cpu |
| PyVista | both | VTK post-processing | MIT | cpu |
| SPlisHSPlasH | both | SPH (pressure solvers DFSPH, IISPH, PBF) | MIT | cpu |
| Warp finite elements and solvers (warp.fem) | both | FEM, MPM, XPBD, SPH kernels on GPU or CPU | Apache-2.0 | l4 |
| XLB | both | lattice Boltzmann (D2Q9, D3Q19, D3Q27) | Apache-2.0 (licence file read) | l4 |
| meshio | engineering | format conversion | MIT | cpu |
| splashsurf | film | marching cubes on an SPH density field | MIT | cpu |
| Blender Mantaflow by script | film | FLIP and grid smoke | GPL-2.0-or-later (inside Blender) | cpu |
| OpenVDB | film | sparse voxel grids | Apache-2.0 | cpu |
| PhiFlow | both | finite difference / staggered grid, differentiable | MIT | cpu |
| PySPH | engineering | SPH (WCSPH, TVF, EDAC, DPSPH) | BSD-3-Clause (licence file read) | cpu |

## Not verified

- The Martin and Moyce and SPHERIC reference data were not fetched; only the case names are cited.
- No CPU timing for interFoam was found; the one figure is a Reddit post about a GPU port.
- Whether Newton's MPM exposes viscosity models beyond the single `viscosity` number.

## Sources

- https://github.com/Autodesk/XLB
- https://github.com/CoolProp/CoolProp
- https://github.com/DualSPHysics/DualSPHysics
- https://github.com/FEniCS/dolfinx
- https://github.com/InteractiveComputerGraphics/SPlisHSPlasH
- https://github.com/InteractiveComputerGraphics/splashsurf
- https://github.com/NVIDIA/warp
- https://github.com/OpenFOAM/OpenFOAM-dev
- https://github.com/clawpack/clawpack
- https://github.com/newton-physics/newton
- https://github.com/nschloe/meshio
- https://github.com/projectchrono/chrono
- https://github.com/pyvista/pyvista
- https://gitlab.onelab.info/gmsh/gmsh
- https://github.com/MP-AI-20/mechanical-engineering-skills (guide read, MIT)
- https://github.com/lzwei196/KISS-Knowledge-Infrastructure-for-Scientific-Simulation (guide read, MIT)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/liquid.py` · check: `target.json` names the quantity, unit and tolerance, for example the front reaches the probe at 0.8 s within 5 percent · search: "liquids", "define the target", "liquid simulation"
2. **Write the smallest model** · ops `particles.batch` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "liquids representation", "dam break"
3. **First test on trunk** · ops `particles.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: a dam break matches the page's benchmark front speed · search: "first test", "SPH"
4. **Lay out the parts** · ops `particles.batch` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `particles.batch` · world `world_branch {world_id, name}` per part: `tank`, `emitter`, `probes` · check: `tank` writes `src/parts/tank.py` (container and obstacles); `emitter` writes `src/parts/emitter.py` (inflow and the starting volume); `probes` writes `src/parts/probes.py` (probes and wall sensors); each runs alone with trunk's settings and touches nothing else · search: "FLIP", "free surface"
6. **Assemble by merge** · ops `particles.batch` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "splash"
7. **Sweep on branches** · ops `particles.batch` · world `world_branch {world_id, name}` per value of particle spacing (25, 12, 6 mm), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "particle spacing"
8. **Verify** · ops `particles.batch`, `liquid.surface` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "particle spacing"
9. **For film, then tag** · ops `liquid.surface`, `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "liquids for film", "render cache"
### Assemble by merge
Merge tank, then emitter, then probes: the fluid is emitted into a finished container and measured last. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: particle spacing is trunk's (it sets every cost); inflow the emitter branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of particle spacing; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
