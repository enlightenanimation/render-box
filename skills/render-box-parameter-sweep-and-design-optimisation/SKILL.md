---
name: render-box-parameter-sweep-and-design-optimisation
description: Answer a "which" or "how much" question with many runs: which gear ratio, how long a link, how much friction it tolerates, the best design under limits, as a table of runs, the parameters that matter and a best design with its margin. Use it for "which link length gives the longest reach without tipping". Not for one run, a search for failures or fitting parameters to a measured motion.
---

# Parameter sweep and design optimisation

Use it when the question has a "which" or a "how much" in it: which gear ratio, how long a link,
how much friction can it tolerate, which of these 500 start states fall, what is the best design
under these limits. The product is a table of runs, a statement of which parameters matter, and
(for optimisation) a best design with its margin.

Not for: one run (`render-box-single-simulation-study`), searching for failures against a requirement
(`render-box-failure-and-stress-test`), fitting parameters to a measured motion (`render-box-system-identification-and-parameter-fitting`:
`physics.fit`), or training a policy (`render-box-reinforcement-learning-policy`).

## What done looks like

- **A parameter table**: name, unit, bounds, nominal, kind (start state, model, design, controller).
- **A design of experiments**: method and count (Sobol 2^m points; Saltelli N(2D+2) runs).
- **A results table**: one row a run with its parameters, objectives, and a stability flag.
- **Sensitivity**: first-order and total index a parameter with confidence intervals, or at least
  a ranked effect plot.
- **For optimisation**: the best design, its objective, how it was confirmed (other seeds, half
  timestep), whether it sits on a bound, and the Pareto front if there are two objectives.
- Budget used: runs, seconds, machine.

## Define the target first

Write the objective as a number computed from a run (distance, time to rest, peak penetration,
energy used, fell or not) and the constraints (stays upright, joint limits respected). Classify
each parameter, because that decides the route today:

| Parameter kind | Today | Route |
| --- | --- | --- |
| Start position or velocity, constant control | varies by row | `physics.batch` rows |
| Mass, friction, damping, gains, geometry | one model for all rows | one model file a value, as `physics.run` items *(to add: per-row parameter table on `physics.batch`)* |
| Controller or policy parameters | call-bound | `physics.control` sessions *(an environment-stepping operation (not built))* |

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Nominal run** with `physics.run`; confirm it is stable and the objective is computable.
2. **Sample** the parameter space in `sandbox.run` with `scipy.stats.qmc` (Sobol or Latin
   hypercube), never a full grid beyond three parameters.
3. **Start-state sweeps**: write `rows.json` (`{"rows":[{"id","qpos","qvel","ctrl"}]}`) and call
   `physics.batch` once; keep `out/kernel_cache.tar` and pass it as `kernel_cache` afterwards.
   Up to 65,536 rows, count x steps 40,000,000.
4. **Model-parameter sweeps**: generate one MJCF a sample in `sandbox.run`, then send them as
   items of one `physics.run` call (each item its own machine). Keep the count in the hundreds.
5. **Collect**: read each `out/measures.json` and `report.json`; unstable rows are flagged, not
   dropped silently.
6. **Sensitivity**: `physics.optimize` reports each parameter's first-order and total index and the same from half the rows (`indices_stable`); for a quantity it cannot read, rank correlations in `sandbox.run`.
7. **Optimise** the parameters that matter with `physics.optimize`: a `design` file names up to 8 parameters with bounds, the `steps` and the objective; it writes `out/optimum.json`, `out/samples.json` and `out/model_best.xml`. A design scored under a closed-loop controller is still the agent's loop, one call a generation. `physics.fit` is the special case whose objective is a target motion.
8. **Confirm the winner**: other seeds, half timestep, and one look at its frames.
9. **Report**: table, sensitivity chart, best design, caveats.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Dexterous hand | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Bimanual and mobile manipulator | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Wheeled and tracked robot | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Custom mechanism and hardware design | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps; geometry changes need `cad.build` and `mesh.collision` again for each sample | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Humanoid | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Quadruped and legged robot | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Drone and aerial vehicle | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Road vehicle and driving | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Boat and underwater vehicle | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Rigid bodies and contact | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Articulated objects and furniture | core | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps; geometry changes need `cad.build` and `mesh.collision` again for each sample | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Structures under load | core | no FEM operation; the sweep is hand-written scripts | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Molecules and particles | core | no optimiser over chemistry rows; see `render-box-chemistry` for what a row can vary | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Soft and continuum robot | works | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Cloth, rope and thin shells | works | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Soft bodies and elastic solids | works | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Liquids | works | only a block of fluid on a floor; no containers, inflow or rigid coupling; rows vary seeds and start states, parameters need one call a value | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Smoke, gas and aerodynamics | works | no gas or aerodynamics operation; the sweep is hand-written scripts | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Granular material and powders | works | no granular material model; rows vary seeds and start states, parameters need one call a value | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Fracture and destruction | works | no fracture operation; pre-fractured rigid pieces in `physics.run` are the only route; the sweep is hand-written scripts | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Heat and diffusion | works | no heat operation; the sweep is hand-written scripts | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Waves, optics and fields | works | no field solver operation; the sweep is hand-written scripts | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Orbits and many-body gravity | works | no n-body operation; the sweep is hand-written scripts | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Crowds, traffic and agents | works | social-force agents only; no vehicles or learned behaviour; rows vary seeds and start states, parameters need one call a value | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |
| Human body and biomechanics | works | `physics.optimize` varies mass, friction, joint and gravity values under held controls; geometry, flex and controller parameters stay hand-written sweeps | nominal row reproduces the single run; indices stable when the sample doubles; optimum re-run outside the optimiser and not on a bound |

## Add complexity in this order

One parameter, 16 values · two or three parameters, Sobol 64 to 256 · screening of all candidates
(Morris) · optimisation of the top few · a second objective · robustness (the optimum under noise).

## Sub-kinds

Start-state sweep (fall test, throw map) · tolerance study (how much friction or mass error it
survives) · sizing (motor, spring, link length) · gain tuning · morphology choice among discrete
options · multi-objective trade (mass against speed) · robust design (best worst case).

## How it is verified

World 0 at nominal reproduces the nominal run. Repeating the call gives the same table
(`determinism: ALL`). Sensitivity indices come with intervals; indices that do not converge when the
sample doubles are reported as not converged. The optimum is re-run outside the optimiser, at half
the timestep, and is checked for exploiting the simulator (penetration, energy gain, a bound).

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `physics.batch` (MuJoCo Warp), `physics.run` items, `physics.fit`, `physics.measure`, SciPy
in `sandbox.run`. To add: SALib, Optuna, pycma, pymoo (two or three objectives), per-world
parameters in MuJoCo Warp, mjlab's randomisation events, adam or Pinocchio for gradients of rigid
dynamics, Newton for differentiable rollouts. Watch: BoTorch for slow objectives.

## Not available yet

No operation exists yet for these, which the text marks (not built): an optimisation operation over physics runs; an
environment-stepping operation. Where a step names one, take the route it gives for today, or say the step cannot be
done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `src/model.xml` and `sweep.json` · check: the target is written first, for example the lightest link that holds 2 kg with deflection under 1 mm; `world_files` lists every path the recipe names · search: "parameter sweep", "parameter sweep"
2. **Freeze the converged single study** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: mesh and solver settings come from a converged single study · search: "converged study", "freeze settings"
3. **Sweep** · ops `physics.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: one item per variant in one call; every variant the same seed · search: "sweep", "variants"
4. **Optimise** · ops `physics.optimize` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the optimum sits inside the swept range, not at its edge · search: "optimise", "design"
5. **Lay out the parts on trunk** · ops `sandbox.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `physics.optimize` · world `world_branch {world_id, name}` per part: `design`, `cases`, `objective` · check: `design` writes `src/parts/design.xml` (the design parameters); `cases` writes `src/parts/cases.json` (load cases); `objective` writes `src/parts/objective.py` (the objective and limits); each passes its own check alone · search: "design optimisation", "which gear ratio"
7. **Assemble by merge** · ops `sandbox.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge cases"
8. **Branch and compare** · ops `physics.optimize` · world `world_branch {world_id, name}` per alternative (two neighbouring optima), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "optimum"
9. **Verify** · ops `physics.measure`, `physics.fit` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of How it is verified above passes · search: "how it is verified", "verified"
10. **Finish and tag** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "parameter sweep delivery", "report"
### Assemble by merge
Merge design, then cases, then objective. Type the model `mjcf` in `world.types.json`: different bodies, joints and actuators from two branches both land; one attribute changed two ways is a clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: the frozen settings are trunk's; else `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two neighbouring optima) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
