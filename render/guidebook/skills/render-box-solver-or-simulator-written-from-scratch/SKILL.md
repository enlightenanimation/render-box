---
name: render-box-solver-or-simulator-written-from-scratch
description: Write a solver or a small simulator as a program and prove it: the scheme, the code, analytic and published validation cases, the order of convergence and the conserved quantities. Use it for "write me a lattice Boltzmann solver", "a 2D rigid-body engine in Python". Not for using an existing engine to answer a question or for a game prototype.
---

# Solver or simulator written from scratch

Write a solver or a small simulator as a program and prove it: the scheme, the code, analytic and published validation cases, the order of convergence and the conserved quantities. Use it for "write me a lattice Boltzmann solver", "a 2D rigid-body engine in Python". Not for using an existing engine to answer a question or for a game prototype.

## What done looks like

- **The method on one page**: equations, discretisation, time stepping, boundary treatment, the stability limit.
- **The program** as source, with one command that runs a named case.
- **A validation table**: each case, the reference value and its source, our value, the error.
- **A convergence plot**: error against resolution on log axes with the observed order.
- **A conservation line**: mass, momentum or energy drift over a run.
- **Limits stated**: what the solver cannot do and where it becomes unstable.

## Define the target first

Write what is being solved (equations, dimensions, boundary types), the cases it must reproduce with their reference values and bands, the accuracy wanted, and the size and speed it must reach. Choose the validation cases before writing code: one analytic, one from the literature.

Keep the model, the task file, every script and the target sheet as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Smallest form first**: one dimension or two bodies, explicit time stepping, NumPy arrays, no optimisation.
2. **Run a named case**: `sandbox.run` with the entry script; cases live in `src/cases/` as data, not as edits to code.
3. **Compare with the analytic solution** in `src/verify.py` (SymPy or a closed form) and write `errors.json`.
4. **Convergence**: the same case at 3 or more resolutions, written as `errors.json` (`scheme_order`, `levels` of `h` and `error`, `conserved`); `measure.convergence` fits the observed order and gates it and the conserved drift. `examples/solver_template.py` is the form to copy.
5. **Conservation and stability**: track the conserved quantity; find the step size where it fails and compare with the theoretical limit.
6. **Second dimension, real boundaries**, then the literature case.
7. **Cross-check** against an engine where one fits: a rigid-body solver against `physics.run` on the same drop or pendulum, particles against `particles.batch`.
8. **Plot** with matplotlib in `sandbox.run`; **film** the field with `manim.render` or `blender.render` (`render-box-explainer-film-of-a-simulation`).
9. **Speed last**: vectorise, then compile, and show the answers did not change.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (error against the analytic case under 1 percent; observed order of convergence within 0.3 of the scheme's; conserved quantity drifts under 0.1 percent) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (the final time of each of 3 resolutions) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with solver or simulator written from scratch"}`; `docs_list {q: "what number passes for solver or simulator written from scratch"}`; `docs_list {q: "what should I do first on solver or simulator written from scratch"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/solver.py` · `src/run_case.py` · `src/cases/<case>.json` · `src/verify.py`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/run_case.py"}` as saved in the recipe; writes fields as arrays, `errors.json` and plots; seconds to minutes.
**Judge.** From `errors.json` at 3 resolutions: error against the analytic solution under 1 percent on the finest; observed order within 0.3 of the scheme's; mass or energy drift under 0.1 percent. `media.verify` on the field clip if one is made. Look at the field at the final time for ringing and checkerboards. Compare with the parent version at the same steps and seeds. A fail names its cause and the direction of the next change.
**Ladder.** 1 smallest case in one dimension — check: matches the analytic solution within 1 percent · 2 convergence at 3 resolutions — check: observed order within 0.3 of the scheme's order · 3 conservation and stability — check: drift under 0.1 percent; stable at the stated step limit and unstable just above it · 4 a second case from the literature (lookup) — check: the published number inside its stated band · 5 speed and scale (lookup) — check: the same answers to 6 digits as the previous rung. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

Fits every column that has an analytic or published reference case: Rigid bodies and contact; Cloth, rope and thin shells; Soft bodies; Liquids; Smoke, gas and aerodynamics; Granular material; Heat transfer; Structures under load; Molecules and particles; Waves, optics and fields; Orbits and many-body gravity; Crowds, traffic and agents. The system sheets under `docs/systems/` name each column's first analytic test.

## Add complexity in this order

One dimension · explicit stepping · analytic check · second dimension · real boundaries · implicit or higher-order stepping · literature case · performance. Stop at the first level that answers the request.

## Sub-kinds

Rigid-body engine with contact · particle fluid (SPH, position-based) · grid fluid (finite volume, lattice Boltzmann) · finite-element solid or heat · n-body and orbits · molecular dynamics · wave and field solvers · cloth and mass-spring systems.

## How it is verified

An analytic case within 1 percent (required). Observed order of convergence within 0.3 of the scheme's. Conserved quantity drift under 0.1 percent. One published case inside its band. A cross-check against an existing engine where one covers the case. Say plainly which of these were not done.

## Benchmarks that exercise this

None of the catalogued benchmarks scores a hand-written solver directly; the agent exams score a program by a hidden verifier, the same shape as the validation table here. The analytic and literature cases are the test.

## Toolkits

Only the operations named in the steps exist. The packages below are open-source candidates read about in public work; none is in the worker image unless a step above uses it.

Today: Python with NumPy and matplotlib in `sandbox.run`; `physics.run` and `particles.batch` as references; `fem.solve` (linear finite elements on `mesh.volume`'s meshes) and `flow.lbm` (2D lattice Boltzmann) as reference solvers to compare a hand-written one against; `manim.render` and `blender.render` for film. Candidates to add: SymPy (analytic cases), Numba and JAX (speed), Taichi and Warp (GPU kernels), SciPy sparse solvers.

## Not available yet

- Which numerical packages import in `sandbox.run` beyond NumPy and matplotlib has not been checked: probe with a two-line script first. There is no GPU for caller code.
- No research sheet exists for this row yet; this skill is written from the demand notes and general practice, and nothing in it has been run on Render Box.

Common failures and their fixes are in `lessons.md`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `src/solver.py` and `cases/` · check: the target is written first, for example second-order convergence on the analytic case; `world_files` lists every path the recipe names · search: "solver from scratch", "solver from scratch"
2. **The scheme** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: the scheme and its stability limit are written before code · search: "numerical scheme", "stability"
3. **The code on its smallest case** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the analytic case runs · search: "solver code", "analytic case"
4. **Order of accuracy** · ops `measure.convergence` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: three resolutions show the expected order · search: "order of accuracy", "convergence"
5. **Lay out the parts on trunk** · ops `manim.render` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `measure.convergence` · world `world_branch {world_id, name}` per part: `core`, `boundaries`, `io` · check: `core` writes `src/parts/core.py` (the update); `boundaries` writes `src/parts/boundaries.py` (boundary conditions); `io` writes `src/parts/io.py` (inputs and outputs); each passes its own check alone · search: "finite difference", "scheme"
7. **Assemble by merge** · ops `manim.render` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge code"
8. **Branch and compare** · ops `measure.convergence` · world `world_branch {world_id, name}` per alternative (two schemes or two resolutions), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "resolution"
9. **Verify** · ops `sandbox.run`, `measure.convergence` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of How it is verified above passes · search: "how it is verified", "validation"
10. **Finish and tag** · ops `manim.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "solver from scratch delivery", "plot"
### Assemble by merge
Merge core, then boundaries, then io; text merges by lines and touching hunks clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: the update is the core branch's; a boundary stencil both changed is `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two schemes or two resolutions) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
