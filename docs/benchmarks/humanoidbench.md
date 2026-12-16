---
name: humanoidbench
title: HumanoidBench
description: 27 tasks for a Unitree H1 with two Shadow hands (also H1 without hands, and G1): 12 locomotion (walk, stand, run, crawl, hurdle, stair, slide, pole, maze, sit, balance, reach) and 15 whole-body manipulation (push, cabinet, door, truck, cube
aliases: humanoid whole-body + manipulation
systems: dexterous-hand, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: MIT (code); Unitree H1 and G1 and Shadow-hand models in the repository under their makers' terms; scene objects hand-made (not read one by one) (assets); none (data)
---
# HumanoidBench

## What it measures

27 tasks for a Unitree H1 with two Shadow hands (also H1 without hands, and G1): 12 locomotion (walk, stand, run, crawl, hurdle, stair, slide, pole, maze, sit, balance, reach) and 15 whole-body manipulation (push, cabinet, door, truck, cube, bookshelf, basketball, window, spoon, kitchen, package, powerlift, room, insert, high bar). MIT; 807 stars.

- **Tasks:** 27
- **Success check:** dense reward per task built from dm_control-style tolerance terms, plus a per-task success threshold on return; each task class has get_reward and get_terminated (humanoid_bench/envs/<task>.py, tasks.py)
- **Observations:** proprioception, optional egocentric vision and whole-body touch
- **Actions:** 61-dimensional joint position targets for H1 with hands
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** Unitree H1 with two Shadow hands, H1 without hands, G1
- **Definition files:** humanoid_bench/env.py (HumanoidEnv, a Gymnasium MujocoEnv) + robots.py + one Task class a task in envs/ (20 files: walk, hurdle, maze, door, truck, kitchen, basketball, ...) + an MJCF scene per task; ids like h1hand-walk-v0
- **Assets come from:** hand-made

`humanoid_bench/env.py`: `HumanoidEnv(MujocoEnv)` loads `envs/<robot>_<control>_<task>.xml`, a robot from `robots.py` and a task from `tasks.py`. Each task class in `envs/*.py` (`basic_locomotion_envs.py`: `Walk`, `Stand`, `Run`, `Crawl`, `Stair`, `Slide`, `Hurdle`) sets `success_bar` (Walk 700, Stand 800), `get_reward` (products of rewards.tolerance: standing height, upright, small control, speed) and `get_terminated`. Ids such as `h1hand-walk-v0`.

Hand-made scenes; H1, G1 and hand models from their makers, in the repository.

## Build it in Render Box

Verdict: **today**. `today`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. **Robot.** H1 or G1 from Menagerie plus Shadow hands, or the suite's own XML as inputs.
2. **Arena.** the task scene: hurdles, stairs, a maze or a door as boxes and hinges; movable objects from `cad.build` and `mesh.collision`.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): a Task class with `get_reward`, `get_terminated` and a `success_bar`; the suite's `HumanoidEnv` accepts a task class and loads an XML by path, so our scene and task run under its own code (the suite itself is not in the image: supply it as inputs or use the equivalent class).
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes return against the success bar scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: HumanoidBench `h1-walk-v0` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`, and the carried files `env/assets/h1/h1_pos.xml and its meshes` (see Leaves out).
2. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the H1 standing.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 10 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: the benchmark's published returns for its baselines (DreamerV3, TD-MPC2, SAC, PPO) on this task; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected 0) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The four-term product reward with its tolerances, the fall rule, the success bar, position actions.

#### Leaves out

The robot file and meshes (carried; Menagerie's `unitree_h1` is BSD-3-Clause); the hands variant (61-D action);
the other 26 tasks, 15 of them manipulation with scene objects; the hierarchical reaching policies the benchmark
ships.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/humanoidbench/`.

## Checks

The suite's random-action and published TD-MPC2 returns on walk, stand and hurdle are reproduced within one standard deviation over 10 seeds when our scene replaces the original XML.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with HumanoidBench installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/carlosferrazza/humanoid-bench
- Paper: https://arxiv.org/abs/2403.10506
- Licence of code: MIT
- Licence of assets: Unitree H1 and G1 and Shadow-hand models in the repository under their makers' terms; scene objects hand-made (not read one by one)
- Licence of data: none
- Files read: `README.md`; `tree: humanoid_bench/envs/*.py`; `LICENSE`

## Not available yet

- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).

What it needs, in one line: Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie); Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
