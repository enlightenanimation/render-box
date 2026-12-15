---
name: smoke-gas-and-aerodynamics
title: Smoke, gas and aerodynamics
description: Gases and single-phase flow around or through things: lift and drag of aerofoils, wings, cars, drones and buildings; internal flow in ducts, valves and nozzles; ventilation and plumes; fire and smoke spread; compressible flow with shocks.
aliases: smoke simulation, fire and smoke, wind tunnel, airflow, CFD, drag and lift, lattice Boltzmann, airfoil, gas plume, 空气动力学
---

# Smoke, gas and aerodynamics

Gases and single-phase flow around or through things: lift and drag of aerofoils, wings, cars, drones and buildings; internal flow in ducts, valves and nozzles; ventilation and plumes; fire and smoke spread; compressible flow with shocks. Sub-kinds by regime: low-speed incompressible, turbulent (RANS, LES), compressible, buoyant and reacting. Liquid flow in closed pipes uses the same solvers.

## Sub-kinds

### Aerofoil and wing numbers

- Solver: panel plus boundary-layer methods or a learned surrogate (aero.analyze); RANS when separated.
- Decided by: Reynolds number, angle of attack, Mach number.
- Check: NACA 0012 polar; lift slope near 2 pi per radian.

### External flow around a body (car, drone, building)

- Solver: RANS or lattice Boltzmann on a volume mesh.
- Decided by: frontal area, y+, domain size, turbulence model.
- Check: Ahmed body or cylinder drag; three-mesh convergence.

### Internal flow and ventilation

- Solver: RANS with inlets and outlets; pipe formulas first.
- Decided by: flow rate, hydraulic diameter, roughness.
- Check: pressure drop against the Darcy friction factor.

### Transient wakes and vortex shedding

- Solver: unsteady solver, Courant number under 1.
- Decided by: time step, run length of 20 or more cycles.
- Check: Strouhal number 0.164 to 0.165 at Reynolds 100 for a cylinder.

### Film smoke, fire and dust

- Solver: voxel smoke with buoyancy and vorticity confinement, written as OpenVDB.
- Decided by: voxel size, buoyancy, dissipation.
- Check: look, plus mass of smoke against the source rate.

## Representation

A watertight body (STL, STEP) inside a meshed domain (`.msh`, `.su2`, CGNS, OpenFOAM polyMesh) with named boundaries; a solver configuration; fields out as VTU/VTK; force and residual histories as CSV. Lattice Boltzmann takes a voxel mask instead of a mesh. Low-order aerodynamics takes a parametric wing or an aerofoil `.dat`. For pictures: OpenVDB density grids.

## Engines

- **Today:** nothing engineering. `blender.render` with Mantaflow smoke and fire for film; `sandbox.run` with NumPy for a 2D lattice Boltzmann or panel method written by hand; `chem.run` holds Cantera for gas properties and flame temperatures.
- **Later:** PyFR for scale-resolving simulation on the G4; FDS for fire; JAX-CFD and PhiFlow for differentiable studies.
- **Refused:** FluidX3D (non-commercial), Palabos (AGPL); XLB does their job.

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**External aerodynamics by RANS** (body-fitted mesh with boundary layers; Reynolds-averaged Navier-Stokes with a turbulence model (k-omega SST, Spalart-Allmaras); steady forces on a body).

| Parameter | Typical |
|---|---|
| air density, viscosity (15 C) | 1.225 kg/m3, 1.81e-5 Pa s |
| Reynolds number | 1e5 to 1e7 by case |
| first cell y+ | about 1 resolved, 30 to 300 with wall functions |
| domain size | 10 to 20 body lengths each way |
| cells | 1e5 (2D) to 1e7 (3D) |
| residual drop | 4 to 6 orders |

**Unsteady flow by lattice Boltzmann** (uniform lattice of cells streaming and colliding particle distributions (lattice Boltzmann); obstacles are voxels; unsteady by nature).

| Parameter | Typical |
|---|---|
| lattice relaxation time tau | 0.51 to 1 (stable above about 0.505 with good collision models) |
| lattice Mach number | under 0.1 |
| cells across the body | 20 to 100 |
| grid | up to about 500^3 on 24 GB |

**Smoke and fire for film** (density, temperature and velocity on a grid with buoyancy and vorticity confinement, advected semi-Lagrangian; made to look right).

| Parameter | Typical |
|---|---|
| resolution | 64 to 256 cells on the long side |
| buoyancy | solver units |
| vorticity | 0 to 0.5 |
| time scale | 1 |

## Define the target first

Lift, drag and moment coefficients at a stated Reynolds and Mach number with a tolerance; pressure drop across a part in pascals at a flow rate; a Strouhal number; a velocity or temperature at probe points; time for smoke to reach a height. Always state the reference area and length used for coefficients.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## Verify

- **External aerodynamics by RANS** (engine: SU2 or OpenFOAM (to add as cfd.run); AeroSandbox and NeuralFoil for a first answer in seconds). NACA 0012 from NASA's turbulence modelling resource (Re 6e6: CL about 1.09 and CD about 0.0123 at 10 degrees for SST or SA); Ahmed body CD about 0.285 at 25 degrees slant; three meshes and a grid convergence index; forces flat over the last 20% of iterations.
- **Unsteady flow by lattice Boltzmann** (engine: XLB on the L4 (to add as flow.lbm); a D2Q9 NumPy code in sandbox.run for 2D today). Flow past a cylinder: at Re 100 Strouhal number 0.164 to 0.165 and mean CD about 1.33; in the Schafer-Turek channel (Re 20) CD 5.57 to 5.59 and CL 0.0104 to 0.0110; lid-driven cavity centreline velocities against Ghia 1982.
- **Smoke and fire for film** (engine: Blender Mantaflow by script through blender.render; PhiFlow for a differentiable version). None physical: numerical dissipation depends on resolution and the step. State that it is a look. For a real plume use FDS and compare the centreline temperature with a plume correlation.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Lid-driven square cavity at Reynolds number 100.

**Operation.** `sandbox.run`

**Set-up.** A NumPy stream-function and vorticity solver on a 129 x 129 grid, lid speed 1, run to steady state.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"reynolds": 100, "grid": 129, "lid_speed": 1.0, "steady_tolerance": 1e-07}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| minimum horizontal velocity on the vertical centreline | -0.2109 | lid speeds | 3 % | Ghia, Ghia and Shin 1982 table (recalled, not re-read) |
| height of that minimum | 0.453 | cavity heights | 0.02 | same table |

Also check: steady: change per step under 1e-7; net flow through any horizontal line is zero within 1e-6; value changes under 1 % from 65 to 129 points.

## Common failures

- Coefficients quoted without reference area, Reynolds number or turbulence model.
- A domain too small, so the walls squeeze the flow and raise drag.
- A wall-function mesh used with a wall-resolving model, or the reverse (check y+).
- A steady solver forced onto an unsteady flow: residuals stall and forces oscillate; switch to unsteady and average.
- Lattice Boltzmann run at too high a lattice Mach number, or with too few cells across the body.
- One mesh, no convergence study.
- Film smoke presented as a ventilation result.

## For film

Write density (and temperature and velocity when asked) as one OpenVDB grid per film frame with the voxel size in metres in the receipt, z up, 24 or 30 fps; Blender reads the sequence as a volume. Keep the same grid transform for the whole shot so the plume does not jump. The wind table is shared with cloth and hair.

## Benchmarks

- **FluidLab** (2023; code no SPDX licence detected by GitHub). Engine: Taichi (FluidEngine: MPM/PBD/Stable Fluids, differentiable). Success check: task loss on particle distribution (e.g. latte art target, pouring) fluidlab/fluidengine/losses.
- **Frontier-Eng** (2026; code not read). Engine: task-specific simulators and verifiers. Success check: frozen verifiers give a continuous score with hard feasibility limits; Medal Score against frozen baselines.

The catalogue is thin here although the column ranks fourth in demand: no entry scores a flow solver against a reference force. Requests filed for CFD agent benchmarks.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### SciMate-AI/HPC-Skills/skills/hpc-openfoam/SKILL.md (MIT)

- Teaches: an OpenFOAM skill is a short router plus reference files read on demand: boundary-condition syntax, turbulence inlet estimates, schemes, whole-case recipes (internal, external, free surface, buoyant), function objects, error recovery. Our cfd.run spec has the solver but not this split.
- Steps to take over: check the mesh (checkMesh thresholds) before any solve; define force, probe and y+ function objects before the run, not after; start with first-order convection and move to second order once the run is stable; keep an error dictionary keyed by the log line.
- Agent loop: look up (recipes), write source (case files), judge (log and function objects).
- Does not transfer: the cluster scheduler playbook; our calls are one machine, 16 cores.

### yakovlev-i-a/dsh-openfoam-workbench/skills/openfoam-stats/SKILL.md (Apache-2.0)

- Teaches six checks our measure block lacks. (1) Skin friction from the wall-shear function object, Cf = |tau_w| / (0.5 rho U^2), never from finite differences of cell centres. (2) Drag and lift: average the last 30 % of the history and report mean and spread. (3) Residual plateau: over the last 10 %, (max - min) / max under 0.05. (4) Quantity drift over the last 10 % under 5 %, 1 % when strict. (5) Three-mesh estimate: r = (fine cells / coarse cells)^(1/dim), p = ln((f_med - f_coarse)/(f_fine - f_med)) / ln r, GCI = 1.25 |(f_fine - f_med)/f_fine| / (r^p - 1); accept under 5 %. (6) Read the same quantity two independent ways and compare.
- Pitfall: cumulative bookkeeping fields that are constant by design give ratios of 0 or 1; a silent zero is a failure, not a result.
- Agent loop: judge and compare. Map: cfd.run measures `converged`, `gci_percent`, `force_mean`, `force_std`.
- Does not transfer: its tool names belong to its own MCP server.

### yakovlev-i-a/dsh-openfoam-workbench/skills/openfoam-schemes/SKILL.md (Apache-2.0)

- Teaches which dictionary owns which term (time, gradient, divergence, Laplacian, surface-normal gradient) and that mesh non-orthogonality, not taste, picks the Laplacian and surface-normal schemes (corrected on good meshes, limited 0.33 on poor ones).
- Rules: write the divergence block with no default so a missing term is an error; a steady case must not carry a transient convection line copied from elsewhere; read the case before proposing a change.
- Agent loop: write source, then judge when a number looks wrong ("scheme or mesh?").

### MP-AI-20/mechanical-engineering-skills/skills/cfd-mesh/SKILL.md (MIT)

- Teaches the first-cell-height recipe our sheet only names: Cf = 0.074 Re^-0.2 (turbulent plate) > tau_w = Cf rho U^2 / 2 > u_tau = sqrt(tau_w / rho) > y1 = y+ nu / u_tau. Worked case: air, 30 m/s, 1 m, y+ 1 gives y1 about 0.012 mm.
- Values: layer growth 1.2 to 1.3 (1.5 at most); inlet and outlet 10 to 20 hydraulic diameters from the last feature; enough layers to cover the boundary layer, about 0.37 L Re^-0.2.
- Agent loop: write source (mesh.volume parameters `first_cell_m`, `growth`, `layers`).

### MP-AI-20/mechanical-engineering-skills/skills/cfd-turbulence/SKILL.md (MIT)

- Teaches a model choice table: k-epsilon family with wall functions (y+ 30 to 300) for free shear and industrial internal flow; k-omega SST integrated to the wall (y+ under 1) as the default for external aerodynamics and adverse pressure gradients; standard k-omega is sensitive to the free-stream value.
- Agent loop: look up, before the mesh is made, because the model fixes the y+ target.
- Does not transfer: long derivations; the sheet needs the table only.

### kimimgo/viznoir/skills/cfd-postprocess/SKILL.md (MIT)

- Teaches an intent-to-view table for our proposed field.plot: overview (surface colour), internal flow (slice with origin and normal), iso-surface, streamlines (seed type and count), time animation, plot over a line, surface integral for force or flux, field statistics.
- Presets by study: external aero shows pressure coefficient, wall shear and streamlines; internal flow shows speed and pressure drop along a line; free surface shows the half-fraction iso-surface; thermal shows temperature slices.
- Agent loop: render, then judge. First step is always to list the fields, time steps and bounds the file holds.

### ashfordeOU/aero-agent-skills (xfoil-analysis) (Apache-2.0)

- Teaches plausibility bands for a polar (lift coefficient within -2.5 to 2.5, drag 0 to 0.2) and that drag from an inviscid run is not a result.
- Warning: its anchor for NACA 0012 at Re 6e6 gives a lift coefficient near 0.82 at 10 degrees, which disagrees with the thin-aerofoil slope (about 1.1) and with our sheet (about 1.09). Do not port the anchor.
- Agent loop: judge, for aero.analyze.

## Not available yet

Operations this sheet names that Render Box does not have: aero.analyze, cfd.run, field.plot, flow.lbm.

- **To add, first:** AeroSandbox with NeuralFoil as aero.analyze (not available yet) (wings and aerofoils in seconds on CPU).
- **To add (engineering):** SU2 and OpenFOAM behind cfd.run (not available yet) with Gmsh meshing; XLB on the L4 as flow.lbm (not available yet) for unsteady flow around arbitrary shapes without meshing.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| AeroSandbox | engineering | vortex lattice, lifting line, surrogate aerofoils, automatic differentiation (CasADi) | MIT | cpu |
| CoolProp + fluids + ht | engineering | equations of state and textbook correlations | MIT (all three) | cpu |
| FEniCSx (DOLFINx) | engineering | finite elements from symbolic weak forms (UFL), PETSc | LGPL-3.0 | cpu |
| Gmsh | engineering | Delaunay/frontal meshing on the OpenCASCADE kernel | GPL-2.0-or-later with a linking exception (per project site; | cpu |
| NeuralFoil | engineering | physics-informed surrogate of a panel/boundary-layer code | MIT (code and bundled weights, same repository) | cpu |
| OpenFOAM (Foundation line) | engineering | finite volume, unstructured mesh | GPL-3.0-or-later (licence file read) | cpu |
| PyVista | both | VTK post-processing | MIT | cpu |
| SU2 | engineering | finite volume, unstructured, discrete adjoint | LGPL-2.1 (licence file read) | cpu |
| Warp finite elements and solvers (warp.fem) | both | FEM, MPM, XPBD, SPH kernels on GPU or CPU | Apache-2.0 | l4 |
| XLB | both | lattice Boltzmann (D2Q9, D3Q19, D3Q27) | Apache-2.0 (licence file read) | l4 |
| meshio | engineering | format conversion | MIT | cpu |
| Blender Mantaflow by script | film | FLIP and grid smoke | GPL-2.0-or-later (inside Blender) | cpu |
| Cantera | engineering | 0D/1D reacting flow | BSD-3-Clause (licence file read) | cpu |
| OpenVDB | film | sparse voxel grids | Apache-2.0 | cpu |
| PhiFlow | both | finite difference / staggered grid, differentiable | MIT | cpu |

## Not verified

- NACA 0012 and Ahmed body numbers are recalled from NASA's turbulence modelling resource and the literature, not fetched today.
- XLB's speed on an L4 (no published figure found in its README).
- OpenVSP's NOSA licence was not read.
- Nektar++ licence not re-read (GitLab).

## Sources

- https://docs.blender.org/manual/en/latest/physics/fluid/index.html
- https://github.com/Autodesk/XLB
- https://github.com/CoolProp/CoolProp
- https://github.com/FEniCS/dolfinx
- https://github.com/NVIDIA/warp
- https://github.com/OpenFOAM/OpenFOAM-dev
- https://github.com/nschloe/meshio
- https://github.com/peterdsharpe/AeroSandbox
- https://github.com/peterdsharpe/NeuralFoil
- https://github.com/pyvista/pyvista
- https://github.com/su2code/SU2
- https://gitlab.onelab.info/gmsh/gmsh
- https://github.com/SciMate-AI/HPC-Skills (guide read, MIT)
- https://github.com/yakovlev-i-a/dsh-openfoam-workbench (guide read, Apache-2.0)
- https://github.com/MP-AI-20/mechanical-engineering-skills (guide read, MIT)
- https://github.com/kimimgo/viznoir (guide read, MIT)
- https://github.com/ashfordeOU/aero-agent-skills (guide read, Apache-2.0)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/flow.py` · check: `target.json` names the quantity, unit and tolerance, for example drag on the cylinder matches the reference coefficient within 5 percent · search: "smoke and gas", "define the target", "smoke"
2. **Write the smallest model** · ops `sandbox.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "smoke and gas representation", "aerodynamics"
3. **First test on trunk** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: flow past a cylinder sheds at the reference Strouhal number · search: "first test", "drag"
4. **Lay out the parts** · ops `sandbox.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `sandbox.run` · world `world_branch {world_id, name}` per part: `domain`, `sources`, `probes` · check: `domain` writes `src/parts/domain.py` (domain, walls and obstacles); `sources` writes `src/parts/sources.py` (smoke, heat and inflow); `probes` writes `src/parts/probes.py` (force and velocity probes); each runs alone with trunk's settings and touches nothing else · search: "vortex shedding", "Strouhal"
6. **Assemble by merge** · ops `sandbox.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "plume"
7. **Sweep on branches** · ops `sandbox.run` · world `world_branch {world_id, name}` per value of grid cell size (three halvings), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "grid cell size"
8. **Verify** · ops `flow.lbm`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "grid convergence"
9. **For film, then tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "smoke and gas for film", "render cache"
### Assemble by merge
Merge domain, then sources, then probes. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: grid size is trunk's; inflow speed the sources branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of grid cell size; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
