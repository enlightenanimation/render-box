---
name: render-box-geometry-clean-up-meshing-and-case-setup
description: Take geometry from CAD or a scan to a runnable solver case: a watertight surface, a volume mesh that meets a quality floor, named boundaries and case files, with a mesh-independence check. Use it for "mesh this manifold for flow", "why does my case crash on the first step". Not for one object's collision hulls or for running and reporting the study.
---

# Geometry clean-up, meshing and case setup

Take geometry from CAD or a scan to a runnable solver case: a watertight surface, a volume mesh that meets a quality floor, named boundaries and case files, with a mesh-independence check. Use it for "mesh this manifold for flow", "why does my case crash on the first step". Not for one object's collision hulls or for running and reporting the study.

## What done looks like

- **A watertight surface**: zero open edges and self-intersections, volume within 1 percent of the original, units stated.
- **A volume mesh** with its quality report: cell count, worst quality, zero inverted cells.
- **Named boundaries**: every face belongs to one named patch (inlet, outlet, wall, symmetry, fixed, loaded).
- **Case files** for the chosen solver, with materials, boundary values and time or iteration control, each with its unit.
- **A mesh-independence line**: the quantity of interest at two mesh levels and their difference.

## Define the target first

Write the quantity the case will be run for (a pressure drop, a lift force, a peak stress, a temperature), its unit and the tolerance that makes it useful; the solver and its input form; the size of the smallest feature that matters. The mesh is good when that quantity stops changing, not when it looks fine.

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Read the geometry** in a `sandbox.run` script: units, bounding size, number of bodies, open edges. A CAD script of our own goes through `cad.build`, whose `size`, `volume` and `solids` checks settle scale first.
2. **Clean**: merge duplicate points, close small gaps, remove slivers and features below the smallest size that matters; keep the original in `assets/`.
3. **Check the shape did not change**: `measure.mesh_match` of the cleaned surface against the original.
4. **Name the boundaries** by position or by face group in the script, never by hand in a viewer.
5. **Mesh coarse first** with `mesh.volume`: `domain` for a part you can write as boxes, spheres, cylinders, polygons and extrusions (with `subtract` for holes), or `surface` for the cleaned closed `.obj`/`.stl`. Its `quality.json` gives the cell count, the worst quality and the inverted count; `measure` compares the meshed volume with the true one. It grades nowhere, so the cell size `h` is set by the smallest feature that matters; refine by halving `h`.
6. **Write the case** from one table of materials and boundary values; every number carries its unit. For `fem.solve` the case is its `problem` `.json`: name boundaries by plane (`{"x": 0}`), box or sphere in a `where`, never by hand in a viewer. For 2D channel or 3D duct flow `flow.lbm` takes the obstacle shapes in cell units instead of a mesh.
7. **Dry check**: a first `fem.solve` must report `residual` and `balance` passing (the supports carry what the loads put in); a `flow.lbm` run must be `stable` and under the `mach` limit.
8. **Two levels**: repeat at `h` and `h/2` (three levels for an order) and compare the quantity of interest from `probes.json`; `measure.convergence` turns three levels into an observed order.
9. Hand the case to `render-box-single-simulation-study` or `render-box-validation-against-experiment-or-theory`.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (zero open edges and self-intersections; no inverted cell; the answer changes under 2 percent between two mesh levels) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the quality report of each mesh level) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with geometry clean-up, meshing and case setup"}`; `docs_list {q: "what number passes for geometry clean-up, meshing and case setup"}`; `docs_list {q: "what should I do first on geometry clean-up, meshing and case setup"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/mesh_case.py` · `src/case/<the case files>` · `assets/<the original geometry>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/mesh_case.py"}` as saved in the recipe; writes the cleaned surface, the mesh and `quality.json`; minutes.
**Judge.** From `quality.json`: 0 open edges, 0 self-intersections, 0 inverted cells, worst cell quality above the solver's floor. `measure.mesh_match` of the cleaned surface against the original: chamfer distance under 1 percent of the bounding size, so clean-up did not change the shape. Look at a section view of the mesh near the walls. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 watertight surface — check: 0 open edges, 0 self-intersections, volume within 1 percent of the original · 2 coarse volume mesh — check: 0 inverted cells; worst quality above the solver's floor · 3 named boundaries and case files — check: every face belongs to one named patch; the case passes a dry check · 4 refinement near walls and wakes (lookup) — check: the answer changes under 2 percent between two levels · 5 parametrised case (lookup) — check: 3 variants mesh unattended with the same quality floor. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

Fits the continuum columns: Liquids; Smoke, gas and aerodynamics; Heat transfer and thermal management; Structures under load; Soft bodies, elastic solids and soft robots; Waves, optics and fields; Granular material and powders. For robots and rigid objects use `render-box-sim-ready-asset-preparation`.

## Add complexity in this order

Surface repair · units and scale · coarse mesh · named boundaries · case files · wall and wake refinement · second level · parameters for variants. Stop at the first level that answers the request.

## Sub-kinds

External flow around a body · internal flow in a duct or manifold · structure under load · heat in a solid · two regions with an interface · mesh from a scan.

## How it is verified

Counts from the quality report (required). Shape distance to the original. The solver's own mesh check. The quantity of interest at two levels within 2 percent. State what was removed in clean-up and the smallest feature kept.

## Benchmarks that exercise this

None of the catalogued benchmarks scores meshing or case setup directly. CADBench, CADPrompt and CAD-Recode score geometry written as a program by shape distance, which is the check step 3 uses. Treat the two-level agreement as the test.

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

Today: `cad.build` for geometry written as a script; `measure.mesh_match`; `mesh.volume` (triangles and tetrahedra, VTU out); `fem.solve` (heat, Poisson, elasticity, modes, Helmholtz on linear elements); `flow.lbm` (2D and 3D lattice Boltzmann); `mesh.collision_set` (collision hulls and visual meshes for many parts in one MJCF); `mesh.from_depth` (a closed mesh from depth pictures); `mesh.flex` (a mesh as a MuJoCo deformable body); Python in `sandbox.run`. Candidates to add: Gmsh as a separate program (graded and boundary-layer meshes; GPL), meshio (format conversion), PyMeshLab (repair), OpenFOAM utilities (blockMesh, snappyHexMesh, checkMesh), FEniCSx and Elmer for nonlinear and higher-order elements.

## Not available yet

- `mesh.volume` makes uniform grid meshes: no grading, no boundary-layer cells, no hex or polyhedral cells, no OpenFOAM or SU2 export (VTU only). `fem.solve` is linear: no plasticity, contact, large strain or turbulence. `flow.lbm` is laminar, on a uniform lattice (no wall model, no free surface).
- No research sheet exists for this row yet; the operations were checked against closed forms on a Mac (a manufactured Poisson solution at order 2, a bar in tension exact, a membrane's modes within 2 percent, Poiseuille flow within 1 percent), not yet on the image.

Common failures and their fixes are in `lessons.md`.
