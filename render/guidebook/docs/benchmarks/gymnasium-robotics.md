---
name: gymnasium-robotics
title: Gymnasium-Robotics (Fetch, Shadow Hand, Adroit, Franka Kitchen, Ant and Point Maze, MaMuJoCo)
description: Goal-conditioned families on MuJoCo: Fetch (reach, push, slide, pick and place), Shadow Dexterous Hand (reach; block, egg, pen, with touch variants), Adroit (door, hammer, pen, relocate), Franka Kitchen, Point and Ant mazes, and Multi-Agent
aliases: gymnasium robotics
systems: dexterous-hand, articulated-objects-and-furniture
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: MIT (code); MIT in repository; Shadow Hand and Adroit models carry their own notices (not read) (assets); none in repository (data)
---
# Gymnasium-Robotics (Fetch, Shadow Hand, Adroit, Franka Kitchen, Ant and Point Maze, MaMuJoCo)

## What it measures

Goal-conditioned families on MuJoCo: Fetch (reach, push, slide, pick and place), Shadow Dexterous Hand (reach; block, egg, pen, with touch variants), Adroit (door, hammer, pen, relocate), Franka Kitchen, Point and Ant mazes, and Multi-Agent MuJoCo. MIT; 1,926 stars.

- **Tasks:** unclear
- **Success check:** is_success = distance between achieved and desired goal under a threshold; sparse or dense compute_reward (robot_env.py and each family's env)
- **Observations:** goal-conditioned dict (observation, achieved_goal, desired_goal); touch sensors variants
- **Actions:** continuous Cartesian or joint targets
- **Language instructions:** no
- **Demonstrations:** D4RL and Minari datasets for Adroit, Kitchen and mazes

## Environment

- **Engine:** MuJoCo
- **Scenes:** 6
- **Objects:** unclear
- **Robots:** Fetch arm, Shadow Dexterous Hand, Adroit hand, Franka Panda, ant, point mass
- **Definition files:** envs/<family>/*.py over robot_env.py with MJCF under assets; maze layouts are Python lists in envs/maze/maps.py
- **Assets come from:** hand-made; mazes procedural from a grid

`gymnasium_robotics/envs/<family>/*.py` over `robot_env.py`: observations are a dict of `observation`, `achieved_goal`, `desired_goal`; `compute_reward` is sparse or dense on goal distance and `is_success` is that distance under a threshold. Mazes are Python grids in `envs/maze/maps.py` turned into MJCF boxes. MJCF and meshes sit under `assets/`.

Hand-made; Shadow Hand and Adroit meshes carry their makers' notices (not read). Menagerie has a Shadow Hand under its own licence.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. **Robot.** the family's MJCF as input files, or a Menagerie hand or arm; mocap-driven Fetch needs a mocap pose, which `physics.control` cannot set, so drive it inside the script.
2. **Arena.** maze walls from a grid written by the script; objects from `cad.build` and `mesh.collision`.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): the goal dict, `compute_reward` and `is_success` as code.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes the success rate scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: Gymnasium-Robotics `PointMaze_UMaze-v3` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 200, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the U of walls, the ball and the target.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 50 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`, `goal`); `world_change` stores it.
4. `sandbox.run`: a waypoint follower over the cell graph with a PD law on the ball (D4RL's data collector has this form); exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected 0) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The point model (copied), the U map as 18 wall boxes of 1 m cells and 0.5 m height, reset and goal cells with
0.25 m noise, velocity clipping, force actions, success within 0.45 m.

#### Leaves out

The continuing-task mode (a new goal after each success), the dense reward, the larger maps and AntMaze (same
maze code, another agent XML); Fetch, Shadow Hand, Adroit and Franka Kitchen tasks of the same library.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/gymnasium-robotics/`.

## Checks

The suite's own class loads our XML by path; success rate of a scripted reach on Fetch and of random actions on the mazes matches the original over 100 episodes.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (D4RL and Minari datasets for Adroit, Kitchen and mazes), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with Gymnasium-Robotics (Fetch, Shadow Hand, Adroit, Franka Kitchen, Ant and Point Maze, MaMuJoCo) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Farama-Foundation/Gymnasium-Robotics
- Paper: https://arxiv.org/abs/1802.09464
- Licence of code: MIT
- Licence of assets: MIT in repository; Shadow Hand and Adroit models carry their own notices (not read)
- Licence of data: none in repository
- Files read: `tree: gymnasium_robotics/envs/`; `README (first 5,000 characters)`

Hand and arm families are also listed under manipulation.

## Not available yet

- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).
- Offline dataset writer: Minari or HDF5 episodes with the environment spec, from rollouts (format exporter, S).

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
