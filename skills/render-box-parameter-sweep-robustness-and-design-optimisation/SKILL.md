---
name: render-box-parameter-sweep-robustness-and-design-optimisation
description: Answer a "which" or "how much" question with many runs: which gear ratio, how long a link, how much friction it tolerates, the best design under limits, as a table of runs, the parameters that matter and a best design with its margin; or find what breaks a design, with failure classes and their margins. Use it for "which link length gives the longest reach without tipping", "how hard a push before it falls". Not for one run or fitting parameters to a measured motion.
---

# Parameter sweep, robustness and design optimisation

Use it when the question has a "which" or a "how much" in it: which gear ratio, how long a link,
how much friction can it tolerate, which of these 500 start states fall, what is the best design
under these limits. The product is a table of runs, a statement of which parameters matter, and
(for optimisation) a best design with its margin.

Not for: one run (`render-box-single-simulation-study`), fitting parameters to a measured motion (`render-box-system-identification-and-parameter-fitting`:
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
2. **Sample** the parameter space in `sandbox.run` with `scipy.stats.qmc` (Sobol or Latin hypercube), never a full grid beyond three parameters.
3. **Start-state sweeps**: write `rows.json` (`{"rows":[{"id","qpos","qvel","ctrl"}]}`) and call `physics.batch` once; keep `out/kernel_cache.tar` and pass it as `kernel_cache` afterwards. Up to 65,536 rows, count x steps 40,000,000.
4. **Model-parameter sweeps**: generate one MJCF a sample in `sandbox.run`, then send them as items of one `physics.run` call (each item its own machine). Keep the count in the hundreds.
5. **Collect**: read each `out/measures.json` and `report.json`; unstable rows are flagged, not dropped silently.
6. **Sensitivity**: `physics.optimize` reports each parameter's first-order and total index and the same from half the rows (`indices_stable`); for a quantity it cannot read, rank correlations in `sandbox.run`.
7. **Optimise** the parameters that matter with `physics.optimize`: a `design` file names up to 8 parameters with bounds, the `steps` and the objective; it writes `out/optimum.json`, `out/samples.json` and `out/model_best.xml`. A design scored under a closed-loop controller is still the agent's loop, one call a generation. `physics.fit` is the special case whose objective is a target motion.
8. **Confirm the winner**: other seeds, half timestep, and one look at its frames.
9. **Report**: table, sensitivity chart, best design, caveats.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (the objective or pass share with its interval; the best design holds at half the timestep) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (step 2500 of every row) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with parameter sweep, robustness and design optimisation"}`; `docs_list {q: "what number passes for parameter sweep, robustness and design optimisation"}`; `docs_list {q: "what should I do first on parameter sweep, robustness and design optimisation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/model.xml` · `src/space.json` (parameters, ranges, objective) · `src/analyse.py` · `assets/<meshes>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `physics.batch {model: "src/model.xml", count: 256, seed: 1, qpos_noise: 0.02, steps: 2500, measures: ["upright", "penetration", "energy", "limits", "speed"]}` as saved in the recipe; writes 256 rows of traces and `report.json`; minutes on CPU.
**Judge.** At step 2500 of every row: the objective from `physics.measure`; 0 unstable rows, or each re-run at half the timestep. The best row beats the best of the earlier version by more than the spread across 3 seeds. Look at frames of the best and the worst row. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 one nominal run — check: the requirement is met with a stated margin · 2 one parameter, 16 rows — check: the curve is smooth; 0 unstable rows · 3 seeded batch of 256 rows — check: pass share stated with its 95 percent interval · 4 directed search or optimiser (lookup) — check: the best design holds when re-run at half the timestep · 5 counterexamples minimised and filmed (lookup) — check: each failure class replays from its seed. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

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

## Robustness and stress tests

Finding what breaks a design is a sweep whose objective is the margin of a requirement.
1. Nominal passes first: one `physics.run` meets the requirement with a margin.
2. Coverage: a seeded batch with `physics.batch` (`count`, `qpos_noise`, `qvel_noise`, `seed`); row 0 has no noise.
3. Separate numerical from physical: re-run unstable rows of `report.json` at half the timestep; what survives is a real failure.
4. Staircases for one-dimensional limits (drop height, push, payload, slope): report the last passing and the first failing value.
5. Search toward the lowest margins, one batch a generation; minimise each counterexample toward nominal while it still fails.
6. Report failure classes, their margins, and the space that was not searched. "No failure in 1,000 runs" needs its coverage stated.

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
sample doubles are reported as not converged. The optimum is re-run outside the optimiser, at half the timestep, and is checked for exploiting the simulator (penetration, energy gain, a bound).

## Benchmarks that exercise this

| Benchmark | Tasks | What its success check measures |
|---|---|---|
| Eureka (`eureka`) | 29 | a task fitness function F already in each environment (success rate or task score); the model never sees it |
| DrEureka (`dreureka`) | 2 | real-robot distance and time on the ball; in simulation the task score |
| Text2Reward (`text2reward`) | 17 | each benchmark's own success flag |
| Language to Rewards (`language-to-rewards`) | 17 | human-rated task completion per trial |
| RoboBuilder (`robobuilder`) | not counted | not read |
| Text2Robot (`text2robot`) | not counted | velocity tracking and energy of the evolved design |
| Evolution Gym (`evogym`) | 32 | task reward (distance, height, carried object) |
| BesiegeField (compositional machine design) (`besiegefield`) | not counted | simulated distance / throw range |
| SoftZoo (`softzoo`) | 8 | locomotion reward (speed, turning, tracking) softzoo/envs/* |
| EngDesign (`engdesign`) | 101 | evaluate.py per task with rubrics |

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `physics.batch` (MuJoCo Warp), `physics.run` items, `physics.fit`, `physics.measure`, SciPy in `sandbox.run`. To add: SALib, Optuna, pycma, pymoo (two or three objectives), per-world parameters in MuJoCo Warp, mjlab's randomisation events, adam or Pinocchio for gradients of rigid dynamics, Newton for differentiable rollouts. Watch: BoTorch for slow objectives.

## Not available yet

No operation exists yet for these, which the text marks (not built): an optimisation operation over physics runs; an environment-stepping operation. Where a step names one, take the route it gives for today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

Designs scored under a controller: For a car, wheeled robot, boat or drone, `vehicle.run` with `vary` scores a Latin hypercube of designs under its own controller in one call; `objective` picks the best row and the report ranks each value.
