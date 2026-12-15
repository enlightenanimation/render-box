---
name: isaacgymenvs
title: IsaacGymEnvs
description: The 2021 GPU-parallel task set: Ant, Humanoid, AMP humanoid, ANYmal flat and terrain, Shadow and Allegro hand cube reorientation, Franka cabinet and stacking, TriFinger, quadcopter, Ingenuity, cart-pole, ball balance (14 task files).
aliases: 
systems: dexterous-hand, humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: BSD-3-Clause (code); mixed: URDF and MJCF in assets/, several under their makers' terms (not read) (assets); AMP motions from CMU-derived clips (data)
---
# IsaacGymEnvs

## What it measures

The 2021 GPU-parallel task set: Ant, Humanoid, AMP humanoid, ANYmal flat and terrain, Shadow and Allegro hand cube reorientation, Franka cabinet and stacking, TriFinger, quadcopter, Ingenuity, cart-pole, ball balance (14 task files). Code BSD-3-Clause; the simulator is a discontinued NVIDIA binary; archived Oct 2024.

- **Tasks:** 14
- **Success check:** compute_reward and reset buffer in each task file (isaacgymenvs/tasks/<task>.py); hand tasks count consecutive successes at the goal orientation
- **Observations:** GPU tensors of state
- **Actions:** torques or position targets
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym Preview (binary, NVIDIA licence, discontinued)
- **Scenes:** 14
- **Objects:** unclear
- **Robots:** ant, humanoid, ANYmal, Shadow hand, Allegro hand, Franka, TriFinger, quadcopter, Ingenuity, cart-pole, ball balance
- **Definition files:** one Python file a task over VecTask plus a YAML config under cfg/task and cfg/train
- **Assets come from:** hand-made

`isaacgymenvs/tasks/<task>.py` over `VecTask`, with `compute_reward`, `compute_observations`, `reset_idx`, and YAML under `cfg/task/` and `cfg/train/`. Hand tasks count consecutive successes at a goal orientation.

URDF and MJCF under `assets/`, mixed makers' terms.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie ANYmal, Shadow, Allegro; Ant and Humanoid are the Gymnasium XML.
2. **Arena.** plane or height field.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): each task's reward and reset rule as code; the hand task's goal-orientation success counter.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes return or consecutive successes scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: IsaacGymEnvs `Ant` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`, and the carried files `env/assets/nv_ant.xml` (see Leaves out).
2. `physics.run {model: env/scene.xml, steps: 240, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the ant resting on the plane.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 32 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: the suite's PPO settings (`cfg/train/AntPPO.yaml`) on the same files in `sandbox.run`; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected near 0.08 (alive and heading terms only)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The reward term by term with the YAML's weights, the reset ranges, the height end rule with its -2, the
potential-based progress term, 60 Hz control over 2 substeps.

#### Leaves out

PhysX and 4,096 copies on a GPU (equivalent task on MuJoCo); the foot force sensors; the randomization block of
the YAML (off by default); the other tasks (Humanoid, ShadowHand, Anymal, Trifinger).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/isaacgymenvs/`.

## Checks

Random-policy returns and a retrained PPO on Ant reach the published order of return; the hand task counts successes with the same 0.1 rad threshold.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** IsaacGymEnvs cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/isaac-sim/IsaacGymEnvs
- Paper: https://arxiv.org/abs/2108.10470
- Licence of code: BSD-3-Clause
- Licence of assets: mixed: URDF and MJCF in assets/, several under their makers' terms (not read)
- Licence of data: AMP motions from CMU-derived clips
- Files read: `tree: isaacgymenvs/tasks/*.py (14 task files)`; `LICENSE.txt`

Open route: the same tasks live in Isaac Lab, mjlab and Playground.

## Not available yet

- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).

What it needs, in one line: Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
