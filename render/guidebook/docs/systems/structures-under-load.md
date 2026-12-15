---
name: structures-under-load
title: Structures under load
description: Solid things that must carry load without breaking or bending too far: brackets, frames, beams and trusses, robot links and mounts, printed parts, enclosures, bridges and buildings.
aliases: structural analysis, beam bending, truss, finite element analysis, FEA, stress and strain, buckling, bridge load, static load case, 结构分析
---

# Structures under load

Solid things that must carry load without breaking or bending too far: brackets, frames, beams and trusses, robot links and mounts, printed parts, enclosures, bridges and buildings. Sub-kinds: linear static stress, buckling, vibration modes, contact and bolted joints, plasticity, fatigue, topology optimisation.

## Sub-kinds

### Beams, frames and trusses

- Solver: beam elements (frame.solve).
- Decided by: section properties, supports, loads.
- Check: hand formulas; reactions equal loads.

### Solid part under static load

- Solver: volume finite elements.
- Decided by: E, yield, element size, supports.
- Check: NAFEMS LE1 and LE10; mesh refinement.

### Vibration and natural frequencies

- Solver: eigenvalue solve.
- Decided by: mass, stiffness, boundary conditions.
- Check: cantilever first frequency; free-free plate modes.

### Buckling and stability

- Solver: linear buckling, then nonlinear with imperfection.
- Decided by: slenderness, imperfection.
- Check: Euler column load pi^2 E I / L^2.

### Contact, bolts and assemblies

- Solver: nonlinear finite elements with contact (CalculiX).
- Decided by: contact stiffness, friction, preload.
- Check: Hertz contact; penetration reported.

### Printed and composite parts

- Solver: orthotropic material in the real build orientation.
- Decided by: moduli along and across layers, layer strength.
- Check: stress normal to layers against its own allowable.

## Representation

Frames: nodes, members, sections and load cases as JSON. Solids: STEP from `cad.build`, meshed to second-order tetrahedra (`.inp`, `.msh`), with material (E, Poisson ratio, yield, density), supports and loads on named faces. Output: displacement and stress fields (VTU, `.frd`), reactions, mode shapes and frequencies, buckling factors, a safety factor per load case.

## Engines

- **Today:** `cad.build` makes the part and `measure.mesh_match` scores its shape, but nothing computes stress. `sandbox.run` with NumPy can do a truss or frame by direct stiffness written by hand. `physics.run` gives joint reaction forces of a mechanism, which are the loads a structural check needs.
- **Refused:** OpenSees and OpenSeesPy (non-commercial licence), PyMAPDL (needs Ansys). Alternatives: PyNite, CalculiX.

Film grade means fast and plausible with no error bound. Engineering grade means SI units, a published validation and a convergence check. A report says which one produced each number.

## Parameters

**Frames and trusses by direct stiffness** (nodes and members (beams, columns, trusses) with section properties and supports; direct stiffness method; load cases and combinations).

| Parameter | Typical |
|---|---|
| steel E, yield | 200 GPa, 250 to 355 MPa |
| timber E | 8 to 13 GPa |
| concrete E | 25 to 35 GPa |
| deflection limit | span/250 to span/360 |
| load factors | the code's, for example 1.2 dead + 1.6 live |

**Stress in a solid part by finite elements** (a solid part meshed with second-order tetrahedra; linear elastic static analysis for stress, deflection and safety factor; then modal and buckling).

| Parameter | Typical |
|---|---|
| aluminium 6061-T6 E, yield | 69 GPa, 276 MPa |
| PLA print E, strength | 2.5 to 3.5 GPa, 40 to 60 MPa (weaker across layers) |
| element order | second-order tetrahedra (C3D10) |
| elements through a thin wall | at least 2 quadratic |
| target safety factor | 1.5 to 3 |

**Structural design optimisation** (a design domain of density cells; the solver removes material to minimise compliance under a volume limit (topology optimisation), or sweeps a parametric CAD model).

| Parameter | Typical |
|---|---|
| volume fraction | 0.2 to 0.5 |
| SIMP penalty | 3 |
| filter radius | 1.5 to 3 elements |
| grid | 60x20 to 300x100 in 2D |

## Define the target first

Maximum von Mises stress against yield with a stated safety factor; deflection at a point against a limit in millimetres; first natural frequency above a stated value; buckling load factor above 1 by a margin; mass. Give the load cases in newtons and where they act.

## Build it

- **Single simulation study, Engineering report with plots:** target first, the smallest model that can answer it, one verification case from this sheet, then the real case; the report shows the check beside the result.
- **Parameter sweep and design optimisation:** freeze mesh and solver settings from a converged single study, then vary only the design parameters; one item per variant in a single call.
- **Validation against experiment or theory, System identification:** run the named benchmark below at three resolutions; fit only parameters the data can identify, and hold back one measurement to test the fit.
- **Hardware design check, Failure and stress test:** engineering-grade engine only; a film-grade solver may illustrate the answer, never produce it.
- **Explainer film, Interactive demo, Game or toy prototype:** a film-grade solver is allowed and usually right; label the picture as an illustration unless it replays an engineering result.
- **Scene and task environment, Reinforcement or imitation learning, Demonstration generation:** speed and stability matter more than accuracy; use the engine coupled to the robot (MuJoCo flex, Newton) and randomise the material parameters over the ranges in this sheet.

Order of complexity inside any route: geometry and units, one material, gravity or the single load, boundary conditions, then contact, then coupling to another physics, then a sweep.

## Verify

- **Frames and trusses by direct stiffness** (engine: PyNite (to add as frame.solve); a NumPy direct-stiffness script in sandbox.run today). Reactions sum to the applied load to round-off; a simply supported beam gives 5 w L^4 / (384 E I) at midspan and w L^2 / 8 moment; Euler buckling load pi^2 E I / L^2 from the eigenvalue analysis within 1% with four elements per member.
- **Stress in a solid part by finite elements** (engine: CalculiX or scikit-fem behind Gmsh (to add as mesh.volume and fem.solve); cad.build makes the geometry today but nothing solves it). NAFEMS LE1 (elliptic membrane, 92.7 MPa at the target point) and LE10 (thick plate, -5.38 MPa); reactions balance loads; peak stress converges within 5% over two refinements, and a stress that keeps rising at a sharp corner is reported as a singularity, not a result.
- **Structural design optimisation** (engine: pyMOTO or a 99-line-style NumPy code in sandbox.run; cad.build parameters swept through fem.solve once it exists). MBB beam at volume fraction 0.5 reproduces the known truss-like layout and a compliance close to the published value for the same grid and filter; the final design re-analysed as a clean body-fitted mesh keeps stress under the limit.

Every result carries: the conserved quantity it checked, one benchmark from the list above run with the same settings, and a second resolution.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Steel cantilever with an end load: deflection, stress and first frequency.

**Operation.** `cad.build` then `sandbox.run`

**Set-up.** cad.build makes a 1.0 m bar of 50 mm square section; a NumPy beam-element script (20 elements) clamps one end and loads the other with 1000 N.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"length_m": 1.0, "side_m": 0.05, "young_Pa": 200000000000.0, "density_kg_m3": 7850, "load_N": 1000, "elements": 20}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| tip deflection | 3.2 | mm | 1 % | P L^3 / (3 E I), I = 0.05^4 / 12 = 5.208e-7 m^4 |
| peak bending stress at the root | 48.0 | MPa | 1 % | M c / I = 1000 x 0.025 / 5.208e-7 |
| first natural frequency | 40.8 | Hz | 1 % | (1.8751^2 / (2 pi)) sqrt(E I / (rho A L^4)) |

Also check: root reaction equals 1000 N and 1000 N m within 0.1 %; deflection is linear in the load; volume of the built part equals 0.0025 m3 within 0.1 %.

## Common failures

- Stress read at a sharp re-entrant corner or a point load, where it grows without limit as the mesh refines.
- A part left free to move as a rigid body, or over-constrained so thermal or assembly stress is invented.
- First-order tetrahedra: far too stiff in bending. Use second-order.
- Units mixed (mm with Pa, or tonnes with kg).
- Isotropic properties for a layered 3D print.
- A linear result reported past yield or past buckling.

## For film

A stress picture is one colour map with its scale and units on the deformed shape, with the deformation scale factor printed; never an unlabelled rainbow.

## Benchmarks

- **FEABench** (2025; code Apache-2.0). Engine: COMSOL Multiphysics (commercial, licence-gated). Success check: target value within tolerance; executability.
- **EngDesign** (2025; code MIT). Engine: task-specific evaluators (control, structures, robotics and others). Success check: evaluate.py per task with rubrics.
- **CADAgentBench** (2026; code not read). Engine: CAD kernel with an in-loop structural solver. Success check: an isolated rule-based verifier grades true-scale geometry and unseen load checks.
- **StableText2Brick (BrickGPT)** (2025; code MIT). Engine: own stability analysis (Gurobi optional). Success check: validity + physical stability rate.
- **BesiegeField (compositional machine design)** (2025; code no SPDX licence detected by GitHub). Engine: Besiege (commercial Unity game). Success check: simulated distance / throw range.

What these measure against this sheet: most score a goal shape or a task flag (distance of particles or vertices to a target), not a physical quantity. A system test here still needs the reference cases in "How to verify".

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### SciMate-AI/HPC-Skills/skills/hpc-calculix/SKILL.md (MIT)

- Teaches what a CalculiX skill must carry: minimal input-deck templates (static, frequency, thermal), a table of which element goes with which section and material, a table of which step accepts which load and writes which output, and an error dictionary (parse error, singular matrix means a missing support, procedure mismatch).
- Agent loop: write source and judge. Map: fem.solve engine calculix; results come from the .dat and .frd files.
- Does not transfer: cluster launch.

### FidelOdok/MetaForge (validate_stress skill) (Apache-2.0)

- Teaches a verdict procedure: check the mesh, solve, read an accuracy flag, run a mesh-convergence check, cross-check against a hand calculation (a cantilever), and only then say pass or fail against the allowable stress or safety factor. Without convergence the answer is "not established".
- It also states what the check does not cover (fatigue, buckling, contact, plasticity) and says so to the user.
- Agent loop: judge. Map: fem.solve measures `converged`, `hand_calc_ratio`, `safety_factor`.

### kerryhatcher/cad-skills/skills/structural-analysis/SKILL.md (MIT)

- Evidence for our route: this skill already runs CadQuery > Gmsh > scikit-fem from one script, the same chain as cad.build > mesh.volume > fem.solve.
- Teaches five fixed steps: hand calculation and compare; look at a picture of the supports and loads; mesh convergence; for printed parts, stress normal to the layers in the real print orientation, because printed plastic is not isotropic; a safety factor that matches the uncertainty.
- Agent loop: judge and compare.

### ashfordeOU/aero-agent-skills (calculix-nonlinear) (Apache-2.0)

- Teaches a one-line test for a nonlinear solve: a bar with stiffness k0 (1 + alpha u) has residual k0 (u + alpha u^2) - F and the closed-form answer u = (-1 + sqrt(1 + 4 alpha F / k0)) / (2 alpha). Newton iteration with the load in equal steps must land on it; an exhausted iteration budget is "not converged", never a result.
- Agent loop: judge. Use as the smoke test of fem.solve with nonlinear on.

### ashfordeOU/aero-agent-skills (contact-analysis) (Apache-2.0)

- Teaches contact settings: penalty contact gives force = stiffness x penetration, so some penetration always remains; estimate the stiffness as alpha E A / L of the softer part with alpha 10 to 1000, and report the penetration F / k. Lagrange contact removes the tuning but costs iterations.
- Agent loop: write source and judge (report penetration beside stress).

### SciMate-AI/HPC-Skills/skills/hpc-gmsh/SKILL.md (MIT)

- Teaches the mesh hand-off points: name physical groups for every boundary and region the solver needs and re-check them after boolean operations, which renumber entities; mesh size comes from a hierarchy of fields (distance, threshold, box, boundary layer) combined by minimum; pick the algorithm by need (frontal for quality, HXT for speed); structured meshes through transfinite curves and recombination.
- Agent loop: write source for mesh.volume. Pitfall: a mesh with no physical groups exports everything or nothing, depending on the format.

## Not available yet

Operations this sheet names that Render Box does not have: fem.solve, field.plot, frame.solve, mesh.volume.

- **To add, first:** PyNite as frame.solve (not available yet) (pure Python); Gmsh as mesh.volume (not available yet); scikit-fem and CalculiX behind fem.solve (not available yet); PyVista as field.plot (not available yet).
- **To add (design):** sectionproperties for sections; pyMOTO or a NumPy SIMP code for topology optimisation; OpenAeroStruct for wings.

Toolkits to add or widen (declared licence as read):

| Toolkit | Grade | Method | Licence | Machine |
| --- | --- | --- | --- | --- |
| CalculiX | engineering | implicit and explicit finite elements | GPL-2.0 | cpu |
| FEniCSx (DOLFINx) | engineering | finite elements from symbolic weak forms (UFL), PETSc | LGPL-3.0 | cpu |
| Gmsh | engineering | Delaunay/frontal meshing on the OpenCASCADE kernel | GPL-2.0-or-later with a linking exception (per project site; | cpu |
| PolyFEM + IPC Toolkit | engineering | FEM + IPC barrier contact, implicit | MIT (both) | cpu |
| Project Chrono (pychrono) | engineering | multibody + DEM (penalty and complementarity) + FEA + SPH | BSD-3-Clause | cpu |
| PyNite | engineering | direct stiffness (beam, plate, spring elements) | MIT | cpu |
| PyVista | both | VTK post-processing | MIT | cpu |
| fTetWild | both | envelope-based tetrahedralisation | MPL-2.0 | cpu |
| meshio | engineering | format conversion | MIT | cpu |
| scikit-fem | engineering | finite elements (assembly to SciPy sparse) | BSD-3-Clause | cpu |
| sectionproperties + concreteproperties | engineering | 2D finite elements on the section | MIT | cpu |

## Not verified

- NAFEMS LE1 and LE10 target values are recalled.
- PyNite's entry file was not opened today (README and licence only).
- CalculiX build and run time on the hosted CPU machine.

## Sources

- https://github.com/Dhondtguido/CalculiX
- https://github.com/FEniCS/dolfinx
- https://github.com/JWock82/Pynite
- https://github.com/aatmdelissen/pyMOTO
- https://github.com/kinnala/scikit-fem
- https://github.com/nschloe/meshio
- https://github.com/polyfem/polyfem
- https://github.com/projectchrono/chrono
- https://github.com/pyvista/pyvista
- https://github.com/wildmeshing/fTetWild
- https://gitlab.onelab.info/gmsh/gmsh
- https://github.com/SciMate-AI/HPC-Skills (guide read, MIT)
- https://github.com/FidelOdok/MetaForge (guide read, Apache-2.0)
- https://github.com/kerryhatcher/cad-skills (guide read, MIT)
- https://github.com/ashfordeOU/aero-agent-skills (guide read, Apache-2.0)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/structure.py` · check: `target.json` names the quantity, unit and tolerance, for example peak stress stays under yield with a factor of 2 · search: "structures", "define the target", "structural analysis"
2. **Write the smallest model** · ops `sandbox.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "structures representation", "stress"
3. **First test on trunk** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: a cantilever matches the beam formula within 1 percent · search: "first test", "beam"
4. **Lay out the parts** · ops `sandbox.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `sandbox.run` · world `world_branch {world_id, name}` per part: `geometry`, `supports`, `loads` · check: `geometry` writes `src/parts/geometry.py` (members and sections); `supports` writes `src/parts/supports.py` (boundary conditions); `loads` writes `src/parts/loads.py` (load cases); each runs alone with trunk's settings and touches nothing else · search: "load case", "factor of safety"
6. **Assemble by merge** · ops `sandbox.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "cad.build"
7. **Sweep on branches** · ops `sandbox.run` · world `world_branch {world_id, name}` per value of mesh size (three halvings), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "mesh size"
8. **Verify** · ops `measure.mesh_match`, `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "fem.solve"
9. **For film, then tag** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "structures for film", "render cache"
### Assemble by merge
Merge geometry, then supports, then loads. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: sections are the geometry branch's; a load case both changed is `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of mesh size; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
