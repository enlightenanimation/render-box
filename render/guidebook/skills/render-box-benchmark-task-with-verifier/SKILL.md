---
name: render-box-benchmark-task-with-verifier
description: Build a task that scores someone else's work: a robot task with a success test, a simulation exercise with a hidden reference answer, an agent exam item, a regression suite for a simulator or policy, as a folder another program runs and a number it returns. Use it for "a benchmark task for stacking three cubes". Not for training a policy, comparing two controllers once or checking one's own result.
---

# Benchmark task with verifier

Use it when a person wants a task that **scores someone else's work**: a robot task with a success test,
a simulation exercise with a hidden reference answer, an agent exam item, a leaderboard entry, a
regression suite for a simulator or a policy. The product is a folder another program can run and a number
it returns.

Not for: training a policy (`render-box-reinforcement-learning-policy`), comparing two existing controllers once
(`render-box-policy-or-controller-evaluation`), or checking one's own result against theory (Validation against
experiment or theory). Those skills make results; this skill makes the **judge**.

## What done looks like

1. A task folder with the agent-visible files apart from the hidden ones, linted (`render ale lint` pass,
   or `gymnasium.utils.env_checker.check_env` with no warning for an environment).
2. The verifier returns **0 on an empty submission and 1 on the oracle**, each in a fresh `sandbox.run`.
3. At least 3 hidden instances (5 or more for a stochastic task), each with a clean physics check:
   `physics.run` with measures `penetration`, `energy`, `limits`, `speed`, every row stable.
4. The score is an outcome in [0, 1] and never a time. For a stochastic task: the number of episodes and
   the confidence interval are stated (50 episodes gives about +/- 14 points at 50% success; 500 gives
   about +/- 4.4).
5. A partial solution scores strictly between the empty and the oracle scores (one probe at least), so
   the metric can rank, not only pass.
6. The same seed gives the same score twice (`measure.replay` on two runs of the verifier).

## Define the target first

Write these five lines before any file:

- **Claim**: what a high score proves ("the arm placed the cube within 2 cm and let go").
- **Outcome metric**: the measured quantity, its tolerance and its unit; how it maps to [0, 1].
- **What varies between instances**: poses, masses, friction, lighting, seed. What never varies.
- **What the agent sees**, and what only the verifier sees.
- **Budgets**: agent time, verifier time, CPUs, memory, GPU 0 or 1.

Then pick the form: an **ALE task folder** (today's route), a **Gymnasium environment** with a success
flag in `info`, or a **suite task** in an existing harness (LIBERO, robosuite, ManiSkill, Meta-World form).

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Build or take the world: MJCF and meshes (`cad.build`, `mesh.collision`), or a Real2Sim scene
   (`real2sim.reconstruct`, `real2sim.fit_pose`). Keep it as a versioned world.
2. Prove the scene is sound before it judges anyone: `physics.run {measures: [penetration, energy, limits, speed]}`; read `report.json` stability. Fix the scene, never the tolerance.
3. Write the oracle (`solution/solve.sh`): a scripted controller through `physics.control`, or the reference numbers. Run it; keep its trace.
4. Write `hidden/verify.py`: reads the submission, replays or measures, writes `{"reward": r}`. It reads no clock and no network. For a motion: `measure.trajectory` logic (rms within a tolerance in metres). For a shape: `measure.mesh_match` logic. For a physical state: the checks of `physics.measure`.
5. Make hidden instances as forks (`world_create {fork}` or `world_branch`), named `i0..iN`; run step 2 on each.
6. Export and lint: `world_export`, then `render ale export` and `render ale lint` on the user's own computer (see `render-box-robotics-export`).
7. Prove the verifier in fresh `sandbox.run` calls: empty submission, oracle, one partial, one wrong answer that looks right (the oracle on the wrong instance).
8. Write the task card: claim, metric, tolerance, instances, seeds, budgets, known ways to cheat and how each is closed.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (the verifier returns 0 on an empty submission, 1 on the oracle and something strictly between on a partial one; the same seed scores the same twice) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (each of at least 3 hidden instances) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with benchmark task with verifier"}`; `docs_list {q: "what number passes for benchmark task with verifier"}`; `docs_list {q: "what should I do first on benchmark task with verifier"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/task.toml` · `src/scene.xml` · `src/oracle.py` · `src/verify.py` · `src/selftest.py`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `sandbox.run {entry: "src/selftest.py"}` as saved in the recipe; writes the verifier's scores on empty, oracle and partial submissions as `selftest.json`; seconds.
**Judge.** From `selftest.json`: 0 on empty, 1 on the oracle, a partial score strictly between, the same score twice on one seed. `physics.measure` on each of 3 instances: the scene is stable and solvable. Read the agent-visible files: no ground truth in them. Compare with the parent version at the same steps and seeds: `measure.trajectory` between the two traces shows where they part. A fail names its cause and the direction of the next change.
**Ladder.** 1 one instance and its oracle — check: 1 on the oracle, 0 on an empty submission · 2 partial credit — check: one partial solution scores strictly between 0 and 1 · 3 hidden instances from branches — check: at least 3 pass the physics check · 4 leak review (lookup) — check: no ground truth in any agent-visible file · 5 package and lint (lookup) — check: the lint of `render-box-robotics-export` passes. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | exporter writes the ALE form only | success predicate (object within 2 cm of goal, gripper open) over >= 50 seeds; oracle by `physics.control` |
| Bimanual and mobile manipulator | core | exporter writes the ALE form only | task predicate on both objects; base and arm limits respected |
| Humanoid | core | exporter writes the ALE form only | upright and velocity tracking over N seeds; falls counted (upright measure) |
| Quadruped and legged robot | core | exporter writes the ALE form only | velocity tracking on hidden terrain seeds; falls counted |
| Rigid bodies and contact | core | exporter writes the ALE form only | analytic answer: period, restitution height, friction cone angle, energy drift bound |
| Articulated objects and furniture | core | no articulated-object library (PartNet-Mobility class) in the asset store; exporter writes the ALE form only | joint opened past an angle or distance; hidden instances change hinge side and friction |
| Dexterous hand | works | exporter writes the ALE form only | object pose or rotation reached within tolerance; contact stability by penetration |
| Wheeled and tracked robot | works | no lidar model, no navigation stack as an operation; exporter writes the ALE form only | goal reached within radius without collision (contacts measure), path length ratio |
| Custom mechanism and hardware design | works | no assembly-with-joints output from `cad.build`; exporter writes the ALE form only | hidden load cases: range of motion reached, torque under limit, no self-collision |
| Drone and aerial vehicle | works | no rotor aerodynamics or wind model as a sheet; thrust as actuators only; exporter writes the ALE form only | waypoints reached within radius, no crash, attitude limits kept |
| Road vehicle and driving | works | no tyre model, road network or traffic; CARLA-class simulators are GPU-heavy; exporter writes the ALE form only | lap or route completed, lane error bound, no contact |
| Cloth, rope and thin shells | works | cloth only through MuJoCo flex; no dedicated cloth solver or self-collision at scale; exporter writes the ALE form only | strain below a bound and a fold or drape target reached (strain measure) |
| Soft bodies and elastic solids | works | no volumetric FEM solver with material models; exporter writes the ALE form only | deflection of a block or beam within tolerance of the reference solution |
| Smoke, gas and aerodynamics | works | no CFD solver as an operation (OpenFOAM, SU2, lattice Boltzmann); exporter writes the ALE form only | drag or lift coefficient, or a profile, within tolerance of a converged reference |
| Heat and diffusion | works | no heat solver as an operation; a script with scipy works for simple shapes; exporter writes the ALE form only | temperature at probes within tolerance of the analytic or reference field |
| Structures under load | works | no FEA solver as an operation; exporter writes the ALE form only | peak stress and deflection within tolerance of a converged reference; reactions balance |
| Molecules and particles | works | exporter writes the ALE form only | energy, geometry or a rate within tolerance (`chem.measure` fault codes) |
| Crowds, traffic and agents | works | `crowd.run` is social-force walking only: no vehicles, lanes or signals; exporter writes the ALE form only | flow rate, evacuation time band or collisions, over seeds |
| Human body and biomechanics | works | no musculoskeletal model library or muscle sheet; exporter writes the ALE form only | joint angle tracking of a reference motion (`measure.trajectory`) |

Rare: Boat and underwater vehicle, Soft and continuum robot, Liquids, Granular material and powders, Fracture and destruction, Waves, optics and fields, Orbits and many-body gravity.

## Add complexity in this order

One fixed instance with a scripted oracle -> hidden instances with pose changes -> physical parameter
changes (mass, friction) -> visual changes (light, texture, camera) -> a stochastic policy scored over
many seeds -> a suite of tasks with a shared metric and a table -> a leaderboard page.

## Sub-kinds

| Sub-kind | Deliverable | Score |
| --- | --- | --- |
| Manipulation success task | scene, reset distribution, success predicate | success rate over N seeds |
| Locomotion or tracking task | terrain, command, reference | tracking error mapped to [0,1], falls counted |
| Reconstruction or pose task | photos, hidden mesh or pose | error within tolerance |
| Design task | spec, hidden load cases | constraints met, mass or cost |
| Simulation-engineering task | geometry and conditions, hidden reference solution | field or integral error against a converged reference |
| Simulator regression test | a scene with an analytic answer | conserved quantity or closed-form match |
| Agent exam item (ALE form) | `task.toml`, `instruction.md`, `tests/`, `solution/` | reward in [0,1] |

## How it is verified

Empty = 0, oracle = 1, partial in between, wrong-instance oracle below 1; lint passes; every instance
stable; replay gives the same score; no visible file equals or names a hidden one (`ALE_HIDDEN_LEAK`);
the metric names no time (`ALE_WALL_CLOCK_METRIC`).

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

Today: `physics.run`, `physics.control`, `physics.measure`, `measure.trajectory`, `measure.mesh_match`,
`measure.replay`, `sandbox.run`, `world_*`, the `render ale` exporter; in the image `gymnasium` and
`robosuite` (per the physics skill, unprobed).

To add: Gymnasium's environment checker as a lint step; an
exporter to a Gymnasium package and to a LeRobot-style evaluation config; `vla-eval` (Apache-2.0) as the
harness that already speaks 20 or more suites; mjlab (Apache-2.0) for GPU-parallel scoring on MuJoCo
Warp; LIBERO, Meta-World, robosuite, RoboCasa, HumanoidBench task definitions as references (MIT).
Refused: RLBench (custom licence, and its simulator is not open), BEHAVIOR-1K's simulator and Isaac Lab's
simulator (licence-gated): use RoboCasa or mjlab for the same job.

## Benchmarks that exercise this

- **Agents' Last Exam (ALE)**: the form our exporter already writes: a separate verifier writes a reward in [0, 1].
- **LIBERO**: success as a conjunction of named predicates in a task language; copy the predicate list.
- **Meta-World**: one distance threshold per task (for example 3 cm); the simplest honest success test.
- **RoboCasa / RoboCasa365**: a success method per task class built from shared object predicates.
- **ManiSkill 3**: evaluate() returns success per parallel world; the form for batched scoring.
- **HumanoidBench**: a success threshold on return where no single event marks success.
- **RLE-Bench**: scorers that run in a different simulator with hidden randomisation: the anti-overfit pattern.
- **Gym-Anything for Robotics (RoboWorld)**: privileged state held behind a second key, so the agent cannot read the answer.
- **Frontier-Eng**: continuous score with hard feasibility limits, for engineering tasks with no pass or fail.

## Not available yet

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
