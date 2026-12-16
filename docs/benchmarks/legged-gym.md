---
name: legged-gym
title: legged_gym
description: The template for legged sim-to-real (ETH RSL and NVIDIA, 2021): one environment class, four robots (ANYmal B and C, A1, Cassie), 4,096 robots in parallel; the paper reports flat walking in under 4 minutes and rough terrain in 20 on one GPU.
aliases: legged gym, legged locomotion on terrain
systems: quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: BSD-3-Clause (code); robot URDFs under their makers' licences (A1, ANYmal B/C, Cassie; not read one by one) (assets); none (data)
---
# legged_gym

## What it measures

The template for legged sim-to-real (ETH RSL and NVIDIA, 2021): one environment class, four robots (ANYmal B and C, A1, Cassie), 4,096 robots in parallel; the paper reports flat walking in under 4 minutes and rough terrain in 20 on one GPU. Code BSD-3-Clause; 3,217 stars; needs the discontinued Isaac Gym binary.

- **Tasks:** 5
- **Success check:** no success flag: velocity-tracking reward terms named in the config's rewards.scales, each a _reward_<name> method; reset on base contact or time-out; terrain curriculum promotes robots that walk far enough (legged_gym/envs/base/legged_robot.py)
- **Observations:** proprioception, commands, optional height scan with noise
- **Actions:** joint position targets through a PD law
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Isaac Gym Preview (binary, NVIDIA licence)
- **Scenes:** 2
- **Objects:** 0
- **Robots:** ANYmal B, ANYmal C, Unitree A1, Cassie
- **Definition files:** legged_robot.py (one class for all robots) + a config class per robot (legged_robot_config.py: env, terrain, commands, init_state, control, asset, domain_rand, rewards, noise) + utils/terrain.py (slopes, stairs, discrete obstacles, stepping stones, gaps, pits as a height field or triangle mesh)
- **Assets come from:** procedural terrain; vendor URDF

`legged_gym/envs/base/legged_robot.py`: `step`, `check_termination` (base contact, time-out), `compute_reward` summing `_reward_<name>` methods named in the config (`tracking_lin_vel`, `tracking_ang_vel`, `feet_air_time`, `torques`, `action_rate`, `collision` and others), `_push_robots`, `_update_terrain_curriculum`, `_resample_commands`. `legged_robot_config.py` holds env, terrain, commands, init_state, control (PD gains), asset, domain_rand, rewards, noise. `utils/terrain.py` builds a grid of sub-terrains: pyramid slopes, rough slopes, stairs up and down, discrete obstacles, stepping stones, gaps, pits, as a height field or triangle mesh.

Vendor URDF in `resources/robots/`; procedural terrain.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie ANYmal B and C, Unitree A1 and Agility Cassie in MJCF.
2. **Arena.** the seven sub-terrain kinds written by a NumPy script as one height-field PNG on a difficulty grid.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): the config's reward names and scales as a dict, the termination rule, command resampling, PD targets at 50 Hz, pushes through `xfrc_applied`.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking error and fall rate scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: legged_gym, one environment: velocity tracking on a terrain grid (written, not run)

Written from the suite's files, not run.

Stands for the rough-terrain velocity task of legged_gym, Isaac Lab, mjlab, MuJoCo Playground and Unitree RL, rebuilt
as *equivalent tasks* on the MuJoCo that Render Box runs.

| File | Is |
| --- | --- |
| `env/terrain.py` | the terrain generator: 5 difficulty levels by 4 kinds (pyramid slope, rough slope, stairs, stepping stones) as one height field, with start pads listed in `terrain.json` |
| `env/env.py` | the environment: PD position targets at 50 Hz over 200 Hz physics, command resampling, pushes, friction and mass randomization, eight of legged_gym's reward terms, fall termination |
| `hidden/verify.py` | the verifier: a submitted ONNX policy on hidden seeds, levels and instances; score = mean of (not fallen) x (1 - tracking error) |
#### Calls, in order

1. Robot: a Unitree Go1 MJCF with its meshes as input files (MuJoCo Menagerie `unitree_go1`, BSD-3-Clause by its folder
   licence: read it). Write `scene.xml` that includes the robot file and `terrain.xml`, with torque actuators.
2. `sandbox.run {runtime: "python", entry: "terrain.py", argv: ["0", "out"]}` writes `terrain.png`, `terrain.xml`, `terrain.json`.
3. `physics.run {model: scene.xml, steps: 2000, count: 64, qpos_noise: 0.1, measures: ["penetration", "energy", "limits", "speed"], frames: 4}`:
   every row stable on the start pad, and a look at the terrain. `physics.batch` with `count: 4096` for the fall test.
4. `sandbox.run` with `env.py`: zero and random actions for 20 episodes a level; returns finite, falls occur, no
   termination at step 0.
5. Instances: fork the world for each hidden terrain seed (`i0`, `i1`, ...), run steps 2 and 3 in each.
6. `world_export`, `render ale export`, `render ale lint`; prove the verifier at 0 (no policy) and with the oracle.

#### Covered, and left out

Covered: the task definition (commands, reward terms and scales, termination, terrain kinds, pushes, randomization).
Left out: training (4,096 parallel robots on GPU; `physics.batch` cannot carry a policy, so the oracle policy must be
trained elsewhere or on CPU for hours), the terrain curriculum (env.level is set by the caller), height-scan
observations, actuator-network models, motor delay, the gap and pit sub-terrains, and an ONNX runtime in the
verifier's container, which is assumed. `# unverified:` marks lines that depend on a model's names or a file convention.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/legged-gym/`.

## Checks

A legged_gym ANYmal C policy exported to ONNX walks our terrain grid in MuJoCo with the same level reached in the curriculum, give or take one, over 1,000 robots.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** legged_gym cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/leggedrobotics/legged_gym
- Paper: https://arxiv.org/abs/2109.11978
- Licence of code: BSD-3-Clause
- Licence of assets: robot URDFs under their makers' licences (A1, ANYmal B/C, Cassie; not read one by one)
- Licence of data: none
- Files read: `tree: legged_gym/envs/base/legged_robot.py, legged_gym/utils/terrain.py`; `LICENSE`

Open route: Isaac Lab on Newton, mjlab, Playground, unitree_rl_gym's MuJoCo replay.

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
