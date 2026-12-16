---
name: soft-bodies-elastic-solids-and-soft-robots
title: Soft bodies, elastic solids and soft robots
description: Volumes that deform and recover: rubber parts, seals and gaskets, gripper pads, tyres, foam, gels, food, soft tissue and organs, plush toys.
aliases: soft bodies and elastic solids, soft body simulation, jelly, rubber deformation, elastic solid, hyperelastic material, FEM soft body, squishy object, deformable solid, 软体仿真
---

# Soft bodies, elastic solids and soft robots

Soft robots whose whole body bends (pneumatic fingers, continuum arms, crawlers) have their own page: `docs/systems/soft-and-continuum-robot.md`.

Volumes that deform and recover: rubber parts, seals and gaskets, gripper pads, tyres, foam, gels, food, soft tissue and organs, plush toys. Sub-kinds: small-strain elastic (metal and plastic parts belong to Structures under load), large-strain hyperelastic, viscoelastic, elastoplastic (clay, dough).

## Sub-kinds

### Small-strain elastic part

- Solver: linear finite elements.
- Decided by: E, nu, load.
- Check: patch test; Cook membrane.

### Rubber and tissue (large strain, nearly incompressible)

- Solver: hyperelastic finite elements with mixed or quadratic elements.
- Decided by: shear modulus, bulk modulus or nu close to 0.5, material law.
- Check: uniaxial stretch curve against the neo-Hookean formula; volume change under 1 %.

### Dough, clay and plastic flow

- Solver: MPM with a plastic yield law (film to mid grade).
- Decided by: yield stress Pa, hardening, particle spacing.
- Check: final shape against a squeeze test; volume conserved.

### Soft contact and tactile pads

- Solver: finite elements with intersection-free contact (contact.fem).
- Decided by: pad modulus, friction, indentation depth.
- Check: Hertz contact radius and force for a sphere on a flat.

### Bouncing and jiggling for film

- Solver: position-based or flex bodies.
- Decided by: stiffness, damping, substeps.
- Check: first against last state for loops; no inversion.

## Representation

A tetrahedral or hexahedral mesh (`.msh`, `.vtu`, `.inp`) from mesh.volume (to add), with a material law and its constants, density, and contact pairs. Alternatives: material points (MPM) or a surface with constraints. MJCF `flexcomp dim=3` for robot scenes. Output: displacement and stress fields per step (VTU), or a deformed surface sequence.

## Engines

- **Today:** `physics.run` with MuJoCo `flexcomp dim=3` for coarse soft objects in robot scenes; `particles.batch` cannot do it (water only); Blender soft body for film.
- **Film only:** position-based and reduced models (Blender, Simplicits).

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Elastic solid as hyperelastic FEM** (tetrahedral mesh with a hyperelastic material (Neo-Hookean, Mooney-Rivlin, Ogden), density and contact).

| Parameter | Typical |
|---|---|
| rubber E | 1 to 10 MPa |
| silicone E | 0.05 to 1 MPa |
| gel or tissue E | 1 to 100 kPa |
| Poisson ratio | 0.45 to 0.499 |
| density | 900 to 1,200 kg/m3 |
| mesh | 5k to 200k tetrahedra |
| time step | 1 to 10 ms implicit |

**Elastic solid as material points** (particles of a continuum on a background grid (MPM) with an elastic or elastoplastic law; handles tearing and merging).

| Parameter | Typical |
|---|---|
| particle spacing | half the grid cell or less |
| grid cell | 5 to 25 mm |
| E for jelly | 1e4 to 1e6 Pa |
| time step | 1e-4 to 1/120 s (implicit allows the larger) |
| particles per cell | 8 |

**Soft body as position constraints (film)** (surface or volume points under position constraints (XPBD) or a reduced skinning field; fast and stable, stiffness depends on iterations).

| Parameter | Typical |
|---|---|
| compliance | 1e-8 to 1e-4 m/N |
| iterations | 4 to 20 |
| substeps | 2 to 10 |
| time step | 1/240 to 1/60 s |

## Define the target first

Force against displacement of a compression or indentation (N at mm); contact pressure and area on a seal; peak strain below the material's limit; a grasp that holds without slipping at a stated friction; deformation shape matching a photo or scan within a stated distance.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## Verify

- **Elastic solid as hyperelastic FEM** (engine: PolyFEM with IPC contact or FEBio (to add); MuJoCo flexcomp dim 3 in physics.run today; Warp FEM on GPU). Uniaxial stretch of a block reproduces the analytic Neo-Hookean stress; Cook's membrane tip deflection converges to about 23.96 (linear elastic benchmark); Hertz contact radius a = (3 F R / 4 E*)^(1/3) within 5%; volume conserved to 1% when nu is near 0.5; no inverted elements.
- **Elastic solid as material points** (engine: particles.batch engine mpm (water only today; elastic material to expose through Newton)). A dropped elastic cube bounces to a height consistent with its damping and conserves momentum; resolution doubling changes the deformation under 5%; total mass constant by construction, so check energy drift.
- **Soft body as position constraints (film)** (engine: Blender soft body, Newton XPBD, Kaolin Simplicits: film grade). It cannot be validated as a material: report it as a look. The honest check is visual plausibility plus no penetration and volume within 5%.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Cook's membrane: tapered panel clamped on the left, sheared on the right.

**Operation.** `sandbox.run`

**Set-up.** A NumPy script: plane-stress four-node elements on the trapezoid (0,0), (48,44), (48,60), (0,44); unit shear load spread over the right edge.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"young": 1.0, "poisson": 0.3333333333333333, "load_total": 1.0, "thickness": 1.0, "mesh": "32 x 32 elements"}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| vertical displacement of the top right corner | 23.96 | length units | 2 % | standard reference value for this case (recalled, not re-read) |

Also check: reactions on the clamped edge sum to the load within 1e-6; value rises towards the reference from 8 x 8 to 16 x 16 to 32 x 32; stiffness matrix is symmetric.

## Common failures

- Poisson ratio set to 0.5 exactly: the stiffness matrix becomes singular. Use 0.49 to 0.499 with an element that does not lock.
- Inverted elements after a large step; implicit contact solvers that tunnel thin parts.
- Friction left at a default; grasp results swing entirely on it.
- A material constant taken from Shore hardness by a rule of thumb and presented as measured.
- Mass scaling or softened stiffness used to speed up an explicit run and not reported.

## For film

For a loop, set the load or the driver to be periodic and compare the first and last state: positions within 1 % of the body size and velocities within 5 %, otherwise lengthen the run by one period. Export the surface as a fixed-topology cache (Alembic or per-frame points), metres, z up.

## Benchmarks

- **PlasticineLab** (2021; code no SPDX licence detected by GitHub). Engine: Taichi (DiffTaichi MLS-MPM, differentiable). Success check: soft IoU between final mass grid and target grid, plb/engine/losses.py.
- **DEDO** (2021; code MIT). Engine: PyBullet (FEM soft body). Success check: distance of cloth feature vertices to goal region, dedo/envs/deform_env.py get_reward.
- **ManiSkill-ViTac Challenge** (2024; code Apache-2.0). Engine: SAPIEN + IPC (FEM elastomer). Success check: insertion depth/pose thresholds in envs/*.py.
- **TacEx** (2024; code no SPDX licence detected by GitHub). Engine: Isaac Lab + GIPC soft body + Taxim/FOTS. Success check: task thresholds (ball rolling, pole balance).
- **DaXBench** (2023; code Apache-2.0). Engine: JAX (own MPM + mass-spring cloth, differentiable, batched). Success check: per-task particle metric (IoU to goal) in daxbench/core/envs/*.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### Cai-aa/CAE-Agent-Hub (fenics-fem skill) (MIT)

- Teaches the choices a FEniCSx call needs written down: the weak form of the problem, the function space (linear Lagrange for scalars such as temperature, quadratic for elasticity), mixed boundary conditions, and a convergence study on refined meshes with the observed order.
- It also says when not to use finite elements: a 1D boundary-value problem goes to SciPy, a periodic box to a spectral code.
- Agent loop: look up and write source for fem.solve engine fenicsx.

## Not available yet

Operations this sheet names that Render Box does not have: contact.fem, fem.solve, mesh.volume.

- **To add (engineering):** PolyFEM with IPC contact as contact.fem (not available yet) for squeeze, press-fit and grasp problems; CalculiX through fem.solve (not available yet) for hyperelastic parts with standard contact; FEBio for tissue and silicone material libraries.
- **To add (GPU, learning):** Warp's FEM module and Newton soft bodies; elastic and elastoplastic MPM by exposing Newton's material models in `particles.batch`.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| CalculiX | engineering | implicit and explicit finite elements | GPL-2.0 | cpu |
| FEniCSx (DOLFINx) | engineering | finite elements from symbolic weak forms (UFL), PETSc | LGPL-3.0 | cpu |
| Gmsh | engineering | Delaunay/frontal meshing on the OpenCASCADE kernel | GPL-2.0-or-later with a linking exception (per project site; | cpu |
| MuJoCo deformables (flex, flexcomp, cable) | both | FEM-like flex elements with constraint contact; cables as chained bodies with elasticity plugin | Apache-2.0 | cpu |
| Newton (solvers: implicit MPM, VBD, XPBD, Style3D, MuJoCo) | both | VBD, XPBD, implicit MPM, Featherstone, MuJoCo Warp | Apache-2.0 | l4 |
| PolyFEM + IPC Toolkit | engineering | FEM + IPC barrier contact, implicit | MIT (both) | cpu |
| Project Chrono (pychrono) | engineering | multibody + DEM (penalty and complementarity) + FEA + SPH | BSD-3-Clause | cpu |
| PyVista | both | VTK post-processing | MIT | cpu |
| SOFA + SoftRobots plugin | engineering | implicit co-rotational and hyperelastic FEM, constraint actuators | LGPL-2.1 (SOFA), LGPL-3.0 (SoftRobots); SoftRobots.Inverse i | cpu |
| SPlisHSPlasH | both | SPH (pressure solvers DFSPH, IISPH, PBF) | MIT | cpu |
| Warp finite elements and solvers (warp.fem) | both | FEM, MPM, XPBD, SPH kernels on GPU or CPU | Apache-2.0 | l4 |
| ZOZO contact solver (ppf-contact-solver) | both | cubic-barrier contact, GPU | Apache-2.0 | l4 |
| fTetWild | both | envelope-based tetrahedralisation | MPL-2.0 | cpu |
| meshio | engineering | format conversion | MIT | cpu |
| scikit-fem | engineering | finite elements (assembly to SciPy sparse) | BSD-3-Clause | cpu |
| Blender cloth and soft body by script | film | mass-spring | GPL-2.0-or-later (inside Blender) | cpu |

## Not verified

- Cook's membrane reference (about 23.96) is recalled from the literature.
- No timing was found for PolyFEM or FEBio on 16 cores.
- polyfempy's maintenance (28 stars) may not match the C++ library.

## Sources

- https://github.com/Dhondtguido/CalculiX
- https://github.com/FEniCS/dolfinx
- https://github.com/InteractiveComputerGraphics/PositionBasedDynamics
- https://github.com/InteractiveComputerGraphics/SPlisHSPlasH
- https://github.com/NVIDIA/warp
- https://github.com/google-deepmind/mujoco
- https://github.com/kinnala/scikit-fem
- https://github.com/newton-physics/newton
- https://github.com/nschloe/meshio
- https://github.com/polyfem/polyfem
- https://github.com/projectchrono/chrono
- https://github.com/pyvista/pyvista
- https://github.com/sofa-framework/sofa
- https://github.com/st-tech/ppf-contact-solver
- https://github.com/wildmeshing/fTetWild
- https://gitlab.onelab.info/gmsh/gmsh
- https://github.com/Cai-aa/CAE-Agent-Hub (guide read, MIT)

## As a training environment

To train or score a policy on this system, write it as a robot environment package (the form is
`skills/render-box-benchmark-environments/package-form.md`): `render env lint` checks it, `rbenv.Core` loads and
steps it, `env.rollout` scores a policy on its frozen episodes and `render env export` writes it for another
benchmark. A soft block is a `flexcomp` of `dim` 3; a read or an atom takes one vertex as `body:<name>_<n>`. It exports as a Gymnasium id only.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/solid.py` · check: `target.json` names the quantity, unit and tolerance, for example the block compresses 10 percent under 50 N within 3 percent · search: "soft bodies", "define the target", "soft body"
2. **Write the smallest model** · ops `particles.batch` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "soft bodies representation", "elastic solid"
3. **First test on trunk** · ops `particles.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: a cantilever's tip deflection matches the beam formula · search: "first test", "FEM"
4. **Lay out the parts** · ops `particles.batch` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `particles.batch` · world `world_branch {world_id, name}` per part: `solid`, `supports`, `loads` · check: `solid` writes `src/parts/solid.py` (mesh and material); `supports` writes `src/parts/supports.py` (fixed faces and contact); `loads` writes `src/parts/loads.py` (forces and moving bodies); each runs alone with trunk's settings and touches nothing else · search: "deformation", "jelly"
6. **Assemble by merge** · ops `particles.batch` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "Young's modulus"
7. **Sweep on branches** · ops `particles.batch` · world `world_branch {world_id, name}` per value of Young's modulus (three values from Parameters above), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "Young's modulus"
8. **Verify** · ops `physics.run`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "MPM"
9. **For film, then tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "soft bodies for film", "render cache"
### Assemble by merge
Merge solid, then supports, then loads. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: Young's modulus is the solid branch's; a support both changed is `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of Young's modulus; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
