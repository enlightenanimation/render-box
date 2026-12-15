---
name: molmospaces
title: MolmoSpaces (MS-Bench, MolmoBot benchmarks)
description: AI2's 2026 MuJoCo ecosystem: iTHOR (120), ProcTHOR-10k (about 120k), ProcTHOR-Objaverse (about 110k) and Holodeck (about 110k) houses converted to MJCF, about 2k THOR and 129k Objaverse objects, robots Franka FR3, RBY1 and Unitree G1, MS-Be
aliases: molmospaces
systems: bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, mapping-localisation-and-navigation
licence: Apache-2.0 (code); ODC-By and CC-BY-4.0 on HF; Objaverse objects keep per-object licences (repo has a licence-policy test) (assets); as assets (data)
---
# MolmoSpaces (MS-Bench, MolmoBot benchmarks)

## What it measures

AI2's 2026 MuJoCo ecosystem: iTHOR (120), ProcTHOR-10k (about 120k), ProcTHOR-Objaverse (about 110k) and Holodeck (about 110k) houses converted to MJCF, about 2k THOR and 129k Objaverse objects, robots Franka FR3, RBY1 and Unitree G1, MS-Bench v1 with 8 atomic tasks and a public leaderboard.

- **Tasks:** 8 atomic tasks in MS-Bench v1 (pick, pick-and-place, open/close, nav-to-object...)
- **Success check:** task classes in molmo_spaces/tasks/*.py (pick_task.py, opening_tasks.py, nav_task.py) judged from MuJoCo state; fixed episodes in benchmark.json (evaluation/benchmark_schema.py, json_eval_runner.py)
- **Observations:** RGB cameras, proprioception
- **Actions:** joint or end-effector targets; mobile base
- **Language instructions:** yes
- **Demonstrations:** MolmoBot-Data on HF (planner-made)

## Environment

- **Engine:** MuJoCo (also exports to Isaac and ManiSkill)
- **Scenes:** iTHOR 120, ProcTHOR-10k ~120k, ProcTHOR-Objaverse ~110k, Holodeck ~110k
- **Objects:** THOR ~2k, Objaverse ~129k
- **Robots:** Franka FR3, RBY1, Unitree G1
- **Definition files:** one MJCF .xml per house with <name>_assets/; benchmark.json episode specs (scene, robot pose, object poses, cameras, instruction); task samplers in tasks/*_sampler.py
- **Assets come from:** hand-made + procedural + generated, all converted to MJCF

- Scene: one MJCF `.xml` a house with a `<name>_assets/` folder, fetched by a resource manager (`docs/assets.md`).
- Episode: a self-contained JSON (scene, robot init_qpos and base pose, object poses, cameras, instruction, task class) defined in `molmo_spaces/evaluation/benchmark_schema.py`, one file an episode under `house_<n>/`.
- Tasks and success: `molmo_spaces/tasks/pick_task.py`, `pick_and_place_task.py`, `opening_tasks.py`, `nav_task.py`, each with a sampler `*_task_sampler.py`; judged from MuJoCo state.
- Runner: `evaluation/json_eval_runner.py`, `eval_main.py`, a policy server.

Code Apache-2.0; data ODC-By and CC-BY-4.0 on Hugging Face; Objaverse objects keep their own licences and the repository tests a licence policy.

## Build it in Render Box

Verdict: **with small additions**. with small additions (a small exporter; the closest to today in this family)

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: **native files**.

This is the one suite of the family on Render Box's own engine. 1. Build a house as MJCF (as above) in its layout. 2. `mesh.collision` for every new object, `physics.run` for stability. 3. Write episode JSON to its schema in `sandbox.run`; validate with the Pydantic models copied as a JSON Schema. 4. Their evaluator loads the house and episodes unchanged.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/molmospaces/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Export 50 episodes in new houses, run MolmoSpaces' own planner policy from its data generation on them and on 50 of its ProcTHOR episodes of the same task, and require success rates within the two-proportion interval.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (MolmoBot-Data on HF (planner-made)), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with MolmoSpaces (MS-Bench, MolmoBot benchmarks) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/allenai/molmospaces
- Paper: https://arxiv.org/abs/2602.11337
- Licence of code: Apache-2.0
- Licence of assets: ODC-By and CC-BY-4.0 on HF; Objaverse objects keep per-object licences (repo has a licence-policy test)
- Licence of data: as assets
- Files read: `docs/assets.md`; `molmo_spaces/evaluation/README.md`; `molmo_spaces/tasks/opening_tasks.py`

## Not available yet

- MolmoSpaces exporter: house MJCF with assets folder and benchmark episode JSON its evaluator loads (format exporter, S; molmospaces (Apache-2.0))
- Procedural house builder to MJCF: floor plan, walls, doors, receptacle regions, rule-based object placement (asset source, M; ProcTHOR generation code (Apache-2.0); Infinigen Indoors (BSD-3-Clause))
- Checked mobile manipulators as MJCF with base, arm and grasp controllers: Stretch, Fetch, Spot arm, Tiago, R1 (asset source, S; MuJoCo Menagerie (per-model open licences))
- Navmesh op for room-scale scenes: geodesic distance, reachable sampling, goal viewpoints, SPL (engine, M; Recast/Detour (zlib licence))

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
22. Navmesh operation (Recast, zlib licence) over a room-scale scene, with geodesic distance and shortest paths for SPL (operation, effort M)
