---
name: heat-transfer-and-thermal-management
title: Heat transfer and thermal management
description: Temperature and anything that spreads the same way: conduction in parts and electronics, cooling by convection and radiation, heating and cooling over time, phase change (melting, freezing), moisture and chemical diffusion, reaction-diffusion patterns.
aliases: heat and diffusion, heat transfer, thermal simulation, heat conduction, cooling fin, heat sink, diffusion equation, temperature field, conjugate heat transfer, reaction-diffusion, 热传导
---

# Heat transfer and thermal management

Temperature and anything that spreads the same way: conduction in parts and electronics, cooling by convection and radiation, heating and cooling over time, phase change (melting, freezing), moisture and chemical diffusion, reaction-diffusion patterns. Sub-kinds: steady or transient conduction, conjugate heat transfer with a moving fluid, radiation-dominated, thermo-mechanical (stress from temperature).

## Sub-kinds

### Conduction in a part or board

- Solver: finite elements or finite differences.
- Decided by: k, power, boundary temperatures.
- Check: NAFEMS T4; energy balance.

### Heatsink and forced-air cooling

- Solver: resistance network with a cited convection correlation; conjugate heat transfer when the flow matters.
- Decided by: h, fin efficiency, air flow.
- Check: junction temperature against the network estimate within 10 %.

### Transient heating and cooling time

- Solver: implicit time stepping; lumped model when Biot is under 0.1.
- Decided by: Fourier number, time constant rho c V / (h A).
- Check: slab series solution; exponential decay of a lumped body.

### Natural convection in a room or cavity

- Solver: buoyant flow solver.
- Decided by: Rayleigh number, Prandtl number.
- Check: de Vahl Davis Nusselt numbers.

### Species diffusion and reaction-diffusion

- Solver: py-pde or finite elements.
- Decided by: diffusivity, reaction rates, domain size.
- Check: spreading width sqrt(2 D t); pattern wavelength.

## Representation

A volume mesh with conductivity, density and specific heat per material, heat sources in watts, and boundary conditions (fixed temperature, heat flux, convection coefficient with ambient, radiation with emissivity). Simple geometries: a regular grid. Output: temperature field (VTU), probe histories (CSV), heat flow through each boundary.

## Engines

- **Today:** `sandbox.run` with NumPy and SciPy for 1D and 2D finite differences or a small sparse solve; `chem.run`'s Cantera for gas properties and heat release. No meshing of a CAD part, so real geometry is out of reach.
- **Watch:** FiPy (phase change), EnergyPlus (buildings), preCICE (coupling two solvers).

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Conduction in a part by finite elements** (temperature on a volume mesh of the real geometry; conduction with convection and radiation boundary conditions; steady or transient finite elements).

| Parameter | Typical |
|---|---|
| conductivity (copper / aluminium / steel / FR4 / air) | 400 / 205 / 45 / 0.3 / 0.026 W/m K |
| natural convection h in air | 5 to 25 W/m2 K |
| forced air h | 25 to 250 W/m2 K |
| emissivity (anodised / polished aluminium) | 0.8 / 0.05 |
| specific heat aluminium | 900 J/kg K |

**Diffusion on a grid** (a scalar field on a regular grid obeying a diffusion or reaction-diffusion equation; finite differences).

| Parameter | Typical |
|---|---|
| diffusivity (aluminium / steel / water / wood) | 9.7e-5 / 1.2e-5 / 1.4e-7 / 1e-7 m2/s |
| explicit stability | D dt / dx^2 at most 1/2 (1D), 1/4 (2D), 1/6 (3D) |
| grid | 64 to 1,024 a side |

**Convection and conjugate heat transfer** (fluid and solid solved together (conjugate heat transfer), or a lumped network of thermal resistances and capacitances for a first estimate).

| Parameter | Typical |
|---|---|
| Biot number for lumped validity | under 0.1 |
| Prandtl number air / water | 0.71 / 7 |
| heat-sink fin spacing in natural convection | 6 to 10 mm |
| turbulent Prandtl number | 0.85 |

## Define the target first

Peak temperature of a named part under a stated power and ambient; time to reach a temperature; heat flow through a wall in watts; a thermal resistance in K/W; a temperature at sensor points matching a measurement within a stated margin.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

- **On Render Box:** `heat.grid` conducts heat on a grid of cells (materials, sources in watts, fixed walls,
  convection with h and T_inf, probes) and checks `energy_balance_rel`; repeat at half `cell_m`. A sweep or the
  rows a fit compares are `vary` (power, k, h, T0) with `values`; fit h and a time constant to a cooling curve in
  `sandbox.run` over those rows. `frames` draws the field for an explainer or a toy.

## Verify

- **Conduction in a part by finite elements** (engine: scikit-fem (to add as fem.solve); CalculiX or Elmer for contact resistance and radiation; none today). Energy balance: heat in equals heat out within 0.1% at steady state; NAFEMS T4 (2D conduction with convection) gives 18.3 C at the target point; a 1D slab matches the analytic series; mesh halving changes peak temperature under 1%.
- **Diffusion on a grid** (engine: py-pde (to add to the sandbox image); plain NumPy in sandbox.run today). A point release spreads as a Gaussian of variance 2 D t per axis; a semi-infinite solid follows erfc(x / (2 sqrt(D t))); total heat constant with insulated walls; second-order convergence in dx.
- **Convection and conjugate heat transfer** (engine: OpenFOAM chtMultiRegionFoam or Elmer (to add); ht, fluids and CoolProp correlations in sandbox.run for the lumped estimate). Differentially heated square cavity (de Vahl Davis 1983): Nusselt number 1.118, 2.243, 4.519 and 8.800 at Rayleigh 1e3 to 1e6; the lumped estimate and the field solution agree within 20% or the report explains why.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Cooling of a slab whose two faces are suddenly held cold.

**Operation.** `sandbox.run`

**Set-up.** A NumPy 1D finite-difference script (implicit, 200 cells): slab 20 mm thick at 100 C, both faces set to 0 C at t = 0.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"thickness_m": 0.02, "diffusivity_m2_s": 1e-05, "initial_C": 100, "face_C": 0, "time_s": 2.0, "cells": 200, "dt_s": 0.001}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| centre temperature at t = 2 s (Fourier number 0.2) | 77.23 | C | 0.5 % | series: (4/pi) exp(-(pi/2)^2 Fo) - (4/(3 pi)) exp(-(3 pi/2)^2 Fo) = 0.7773 - 0.0050 |

Also check: profile symmetric about the centre; heat lost through the faces equals the drop in stored heat within 1 %; value changes under 0.2 % when cells and step are halved.

## Common failures

- A convection coefficient picked from a table and never questioned: it dominates most results. Bracket it and show the sensitivity.
- Radiation ignored for a hot or passively cooled part, where it can carry a third or more of the heat.
- Contact resistance between parts left at zero.
- Explicit time stepping above the stability limit.
- Mixing Celsius and kelvin in radiation terms.
- Reporting a steady result for a device that never reaches steady state in use.

## For film

A temperature field becomes a picture through one colour map with its scale bar and units; export the scalar on the surface per frame, or as OpenVDB for a volume, with the range fixed for the whole shot.

## Benchmarks

- **FEABench** (2025; code Apache-2.0). Engine: COMSOL Multiphysics (commercial, licence-gated). Success check: target value within tolerance; executability.
- **EngDesign** (2025; code MIT). Engine: task-specific evaluators (control, structures, robotics and others). Success check: evaluate.py per task with rubrics.

FEABench needs a commercial solver, so only its problem statements and target values can be reused. Requests filed for open PDE sets.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### yakovlev-i-a/dsh-openfoam-workbench/skills/openfoam-cht/SKILL.md (Apache-2.0)

- Teaches the trap in conjugate heat transfer cases: the two OpenFOAM lines lay regions out differently. One lists a solver per region and runs a multi-region driver; the other groups mesh regions under fluid and solid in a region-properties file, runs one application, and keeps initial fields in a 0.orig folder until they are restored.
- Rule: read the case region by region (fields, patches, schemes per region); an empty patch list at the root means the tool looked in the wrong place, not that the case is broken.
- Agent loop: look up and judge for cfd.run with solids. Pin one OpenFOAM line in the image and say which.

### K-Dense-AI/scientific-agents (heat-transfer-engineer) (MIT)

- Teaches the order of work: draw the thermal resistance network first (k A / L, h A, radiation) and mesh only what the network cannot answer. Lumped model only when Biot = h L / k is under 0.1. Convection is a boundary condition: evaluate properties at the film temperature and cite the correlation with its Reynolds, Prandtl or Rayleigh range. Radiation grows with T^4, so view factors and emissivity decide enclosures. Contact resistance and phase change are named limits, not details.
- Agent loop: define the target and look up, before any solver call. Map: sandbox.run with ht and CoolProp [proposed pack].

## Not available yet

Operations this sheet names that Render Box does not have: fem.solve.

- **To add, first:** py-pde, ht, fluids and CoolProp in the sandbox image (grids and hand-calculation checks); scikit-fem behind fem.solve (not available yet) with Gmsh meshing for parts.
- **To add (coupled):** CalculiX for thermo-mechanical stress; Elmer or OpenFOAM `chtMultiRegionFoam` for conjugate heat transfer; FDS for fire.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| CalculiX | engineering | implicit and explicit finite elements | GPL-2.0 | cpu |
| CoolProp + fluids + ht | engineering | equations of state and textbook correlations | MIT (all three) | cpu |
| FEniCSx (DOLFINx) | engineering | finite elements from symbolic weak forms (UFL), PETSc | LGPL-3.0 | cpu |
| Gmsh | engineering | Delaunay/frontal meshing on the OpenCASCADE kernel | GPL-2.0-or-later with a linking exception (per project site; | cpu |
| OpenFOAM (Foundation line) | engineering | finite volume, unstructured mesh | GPL-3.0-or-later (licence file read) | cpu |
| PyVista | both | VTK post-processing | MIT | cpu |
| SU2 | engineering | finite volume, unstructured, discrete adjoint | LGPL-2.1 (licence file read) | cpu |
| Warp finite elements and solvers (warp.fem) | both | FEM, MPM, XPBD, SPH kernels on GPU or CPU | Apache-2.0 | l4 |
| meshio | engineering | format conversion | MIT | cpu |
| py-pde | both | finite differences on Cartesian, cylindrical, spherical grids | MIT | cpu |
| scikit-fem | engineering | finite elements (assembly to SciPy sparse) | BSD-3-Clause | cpu |
| Cantera | engineering | 0D/1D reacting flow | BSD-3-Clause (licence file read) | cpu |
| PhiFlow | both | finite difference / staggered grid, differentiable | MIT | cpu |

## Not verified

- NAFEMS T4's 18.3 C and the de Vahl Davis Nusselt numbers are recalled from the benchmark papers.
- Material properties are handbook-order values.
- No timing measured; a 100,000-element steady conduction solve should take seconds on 16 cores but that is an estimate.

## Sources

- https://github.com/CoolProp/CoolProp
- https://github.com/Dhondtguido/CalculiX
- https://github.com/FEniCS/dolfinx
- https://github.com/NVIDIA/warp
- https://github.com/OpenFOAM/OpenFOAM-dev
- https://github.com/kinnala/scikit-fem
- https://github.com/nschloe/meshio
- https://github.com/pyvista/pyvista
- https://github.com/su2code/SU2
- https://github.com/zwicker-group/py-pde
- https://gitlab.onelab.info/gmsh/gmsh
- https://github.com/yakovlev-i-a/dsh-openfoam-workbench (guide read, Apache-2.0)
- https://github.com/K-Dense-AI/scientific-agents (guide read, MIT)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/thermal.py` · check: `target.json` names the quantity, unit and tolerance, for example the board's hottest point stays under 85 C at 10 W · search: "heat transfer", "define the target", "heat transfer"
2. **Write the smallest model** · ops `heat.grid` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "heat transfer representation", "thermal"
3. **First test on trunk** · ops `heat.grid` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: a plate with a known flux matches the analytic temperature within 1 percent · search: "first test", "conduction"
4. **Lay out the parts** · ops `heat.grid` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `heat.grid` · world `world_branch {world_id, name}` per part: `geometry`, `sources`, `boundaries` · check: `geometry` writes `src/parts/geometry.py` (solids and materials); `sources` writes `src/parts/sources.py` (heat sources and loads); `boundaries` writes `src/parts/boundaries.py` (convection and sinks); each runs alone with trunk's settings and touches nothing else · search: "convection", "hot spot"
6. **Assemble by merge** · ops `heat.grid` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "heat sink"
7. **Sweep on branches** · ops `heat.grid` · world `world_branch {world_id, name}` per value of heat sink film coefficient (10, 25, 50 W/m2K), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "heat sink film coefficient"
8. **Verify** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "steady state"
9. **For film, then tag** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "heat transfer for film", "render cache"
### Assemble by merge
Merge geometry, then sources, then boundaries. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: conductivity is the geometry branch's; power the sources branch's; a film coefficient the boundaries branch's; else `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of heat sink film coefficient; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
