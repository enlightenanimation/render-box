---
name: d4rl
title: D4RL locomotion and Minari
description: The offline-RL standard: fixed datasets (random, medium, medium-replay, medium-expert, expert) for HalfCheetah, Hopper, Walker2d, Ant mazes, Adroit and Franka Kitchen; scored as 100 x (return - random) / (expert - random).
aliases: d4rl, offline RL datasets
systems: dexterous-hand, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: Apache-2.0 (code); as Gym MuJoCo, Adroit, Kitchen, mazes (assets); datasets CC BY 4.0 (D4RL statement, from memory) (data)
---
# D4RL locomotion and Minari

## What it measures

The offline-RL standard: fixed datasets (random, medium, medium-replay, medium-expert, expert) for HalfCheetah, Hopper, Walker2d, Ant mazes, Adroit and Franka Kitchen; scored as 100 x (return - random) / (expert - random). Apache-2.0; 1,713 stars; Minari (1,719) is the maintained format.

- **Tasks:** unclear
- **Success check:** normalized score = 100 x (return - random) / (expert - random)
- **Observations:** state
- **Actions:** continuous
- **Language instructions:** no
- **Demonstrations:** HDF5 datasets, about 1M transitions a task

## Environment

- **Engine:** MuJoCo
- **Scenes:** unclear
- **Objects:** 0
- **Robots:** half cheetah, hopper, walker2d, ant maze, Adroit, Franka Kitchen
- **Definition files:** Gym envs plus HDF5 datasets; Minari stores episodes with the env spec to rebuild the environment
- **Assets come from:** hand-made

Gym environments plus HDF5 files of observations, actions, rewards, terminals; Minari stores episodes with the environment spec so the environment can be rebuilt.

The environments are the Gymnasium ones; datasets are logged policy rollouts.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. Build the environment as in `gymnasium-mujoco`.
2. Train policies to several skill levels (CPU in `sandbox.run` for the small robots; minutes to hours).
3. Roll each policy out and write the episodes as arrays (NPZ today).
4. Verifier: normalized score of a submitted policy on hidden seeds.

### Worked example: D4RL `maze2d-umaze-v1` (offline data and its normalized score) as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 200, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the U maze, the ball and the fixed target.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 100 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: the waypoint controller that collects the data (`hidden/reference/`); its raw return should be near 161.86; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected 0 (a random policy scores 23.85 raw)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The registered task (sparse reward, 300 steps, fixed target), the two reference scores and the normalized score;
`env/demos/dataset.json` names the keys of the offline data the agent trains from.

#### Leaves out

The original HDF5 files themselves (about 1e6 steps; `open_substitute`: collect with the reference controller
into the same keys, or bring Minari's `D4RL/pointmaze/umaze-v2`); the other 100-odd datasets (MuJoCo locomotion,
AntMaze, Adroit, Kitchen, CARLA).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/d4rl/`.

## Checks

Dataset statistics (mean return, state coverage) of our medium and expert sets fall inside the originals' ranges; an offline algorithm's normalized score on ours is within 10 points of its published score.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (HDF5 datasets, about 1M transitions a task), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with D4RL locomotion and Minari installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Farama-Foundation/D4RL
- Paper: https://arxiv.org/abs/2004.07219
- Licence of code: Apache-2.0
- Licence of assets: as Gym MuJoCo, Adroit, Kitchen, mazes
- Licence of data: datasets CC BY 4.0 (D4RL statement, from memory)
- Files read: `README (first 5,000 characters)`; `LICENSE (first lines) and repository metadata`

## Not available yet

- Offline dataset writer: Minari or HDF5 episodes with the environment spec, from rollouts (format exporter, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
