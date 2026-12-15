---
name: render-box-failure-and-stress-test
description: Find how a design, a scene or a controller fails: where it tips, what push knocks it over, which start states break it, how far a parameter can drift, as a set of counterexamples and a margin. Use it for "what push knocks this robot over", "find start states where the stack falls". Not for a policy's success rate, a search for the best design or material failure under load.
---

# Failure and stress test

Use it when a person wants to know how a design, a scene or a controller fails: where it tips, what
push knocks it over, which start states break it, how far a parameter can drift, whether a
requirement can be violated at all. The product is a set of counterexamples and a margin, not an
average.

Not for: scoring a policy's success rate (`render-box-policy-or-controller-evaluation`), exploring a design
space for the best point (`render-box-parameter-sweep-and-design-optimisation`), material failure under load
(*Structures under load*, *Fracture and destruction* systems own the physics; this skill still owns
the method).

## What done looks like

- **The requirement** in words and as a formula over the trace, with its units.
- **The disturbance space**: each dimension with bounds (start state, push impulse, payload,
  friction, timing).
- **Runs made** and the method (coverage sample, then directed search).
- **Worst margin found**: a signed number; negative means a violation.
- **Counterexamples**: for each, the inputs, the time of violation, a replay and frames.
- **Failure classes**: distinct modes (tips forward, slips, hits a joint limit) with counts.
- **Numerical failures separately**: rows that were unstable, with the reason from `report.json`.
- A statement of what was not searched.

## Define the target first

A stress test needs a pass line. Turn the request into one or more requirements: "never falls"
(always height above h), "recovers within 2 s" (eventually upright within T), "never exceeds the
torque limit", "payload never leaves the gripper". Decide what counts as the environment's fair
range, since a failure outside it is not a finding.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. **Nominal passes**: one `physics.run` satisfies the requirement with a margin.
2. **Coverage**: a Sobol or seeded-noise batch with `physics.batch` (`count`, `qpos_noise`,
   `qvel_noise`, `seed`, or a `rows` file) and `measures: ["upright","penetration","energy",
   "limits","speed","contacts"]`. Row 0 has no noise.
3. **Separate numerical from physical**: read `report.json` stability; re-run unstable rows at
   half the timestep with `physics.run`. What survives is a real failure.
4. **Margin a row**: compute the requirement's margin from `rows.npz` in `sandbox.run`
   *(rtamt (to add) for formulas with time bounds; until then a few lines of NumPy)*.
5. **Directed search**: resample around the lowest margins (cross-entropy or CMA-ES on the
   margin), one batch a generation *(a failure-search operation (not built))*.
6. **Staircases** for one-dimensional limits: drop height, push impulse, payload, slope, each as
   rows in rising order; report the first failing value and the last passing one.
7. **Closed-loop subjects**: a controller under test runs through `physics.control` sessions,
   which is slow for many rows *(an environment-stepping operation (not built) for batches with a policy in the loop)*.
8. **Minimise** each counterexample: shrink toward nominal while it still fails.
9. **Replay and film** the counterexamples: `physics.run` with `frames`, or `export_row` caches.
10. **Report** classes, margins and the unsearched space.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Dexterous hand | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Bimanual and mobile manipulator | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Wheeled and tracked robot | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Custom mechanism and hardware design | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Humanoid | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Quadruped and legged robot | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Drone and aerial vehicle | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Road vehicle and driving | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Boat and underwater vehicle | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks; a controller under test runs only one world at a time (`physics.control`) | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Rigid bodies and contact | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Articulated objects and furniture | core | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Fracture and destruction | core | no fracture operation; pre-fractured rigid pieces in `physics.run` are the only route; no stability verdict outside the physics ops | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Structures under load | core | no FEM operation; no stability verdict outside the physics ops | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Soft and continuum robot | works | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Cloth, rope and thin shells | works | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Soft bodies and elastic solids | works | no margin monitor (rtamt) or directed search a failure-search operation (not built); pushes are start velocities only, no timed disturbance; soft contact understates impact peaks | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Liquids | works | only a block of fluid on a floor; no containers, inflow or rigid coupling | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Smoke, gas and aerodynamics | works | no gas or aerodynamics operation; no stability verdict outside the physics ops | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Granular material and powders | works | no granular material model | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |
| Crowds, traffic and agents | works | social-force agents only; no vehicles or learned behaviour | every counterexample replays and still fails at half the timestep; numerical failures counted apart; coverage stated |

Rare: Heat and diffusion, Molecules and particles, Waves, optics and fields, Orbits and many-body gravity, Human body and biomechanics.

## Add complexity in this order

One disturbance as a staircase · start-state noise · two or three disturbances together ·
parameter drift · timed disturbances · directed search · adversarial sequences.

## Sub-kinds

Drop and impact survival · push recovery · tip-over and slope limit · payload and torque limit ·
joint-limit slam · friction loss (ice, oil) · clutter and collision robustness · timing and latency
tolerance · sensor dropout (with sensor simulation) · solver stress (is the simulation itself sound) ·
soak (long run for drift).

## How it is verified

Every counterexample replays to the same violation with `physics.run` (float64, CPU) and still
fails at half the timestep. Row 0 passes. The coverage sample's size and the best margin are
stated, so "no failure found in N runs" is never read as "cannot fail". Unstable rows are counted
apart. For impact questions, the limits of soft contact are stated, or a hard-contact engine
*(to add: Chrono)* confirms.

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `physics.batch` with seeded noise and the stability verdict, `physics.run`,
`physics.measure`, `physics.control`, NumPy and SciPy in `sandbox.run`. To add: rtamt (margins from
temporal formulas), Optuna or pycma (directed search), Hypothesis (shrinking a counterexample),
SALib (which disturbance matters), Project Chrono (hard impacts), per-world parameters, mjlab.
Method to copy: VerifAI's sampler, monitor and error table. Watch: Scenic, IPC Toolkit, Box3D.

## Not available yet

No operation exists yet for these, which the text marks (not built): a failure-search operation; an environment-
stepping operation. Where a step names one, take the route it gives for today, or say the step cannot be done yet.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `src/model.xml` and `stress.json` · check: the target is written first, for example the push that tips it, within 0.05 m/s; `world_files` lists every path the recipe names · search: "failure and stress test", "failure test"
2. **Baseline** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the design passes at nominal · search: "baseline", "nominal"
3. **Rising stress rows** · ops `physics.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: rows rise until failure; each failure is recorded with its row · search: "stress test", "tipping push"
4. **Bracket the edge** · ops `physics.control` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the edge is bracketed between a pass and a fail · search: "failure edge", "bracket"
5. **Lay out the parts on trunk** · ops `physics.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `physics.control` · world `world_branch {world_id, name}` per part: `design`, `stressors`, `detectors` · check: `design` writes `src/parts/design.xml` (the design); `stressors` writes `src/parts/stressors.json` (pushes, starts, ranges); `detectors` writes `src/parts/detectors.py` (failure tests); each passes its own check alone · search: "stress", "where it tips"
7. **Assemble by merge** · ops `physics.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge stressors"
8. **Branch and compare** · ops `physics.control` · world `world_branch {world_id, name}` per alternative (two failure definitions), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "definition"
9. **Verify** · ops `physics.measure`, `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of How it is verified above passes · search: "how it is verified", "verified"
10. **Finish and tag** · ops `physics.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "failure and stress test delivery", "failure film"
### Assemble by merge
Merge design, then stressors, then detectors. Type the model `mjcf` in `world.types.json`: different bodies, joints and actuators from two branches both land; one attribute changed two ways is a clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a failure test is the detectors branch's; else `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two failure definitions) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
