---
name: isaac-lab
title: Isaac Lab task set
description: NVIDIA's robot-learning framework, the successor of IsaacGymEnvs and Orbit: more than 30 ready environments (README) across legged velocity tracking on flat and rough ground, humanoids, hands, arms, drones.
aliases: GPU RL task zoo, isaac lab
systems: dexterous-hand, humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: BSD-3-Clause (isaaclab_mimic Apache-2.0) (code); USD assets on NVIDIA's Nucleus server under NVIDIA terms (not read); Isaac Sim itself is licence-gated for some uses (assets); none (data)
---
# Isaac Lab task set

## What it measures

NVIDIA's robot-learning framework, the successor of IsaacGymEnvs and Orbit: more than 30 ready environments (README) across legged velocity tracking on flat and rough ground, humanoids, hands, arms, drones. Code BSD-3-Clause; 8,850 stars. The 2026 main branch also runs on Newton, but robots and scenes are USD files served by NVIDIA and several workflows still need Isaac Sim.

- **Tasks:** 30
- **Success check:** termination manager terms (time_out, base contact, bad orientation) and reward manager terms in each task's mdp/ folder; manipulation tasks add success terms
- **Observations:** observation manager groups (policy, critic); cameras, height scans
- **Actions:** joint position, velocity or effort targets; task-space controllers
- **Language instructions:** no
- **Demonstrations:** none in core; Isaac Lab Mimic generates

## Environment

- **Engine:** Isaac Sim PhysX; Newton and others on the 2026 main branch
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** ANYmal B/C/D, Unitree A1, Go1, Go2, H1, G1, Spot, Cassie, Digit, Franka, UR10, Shadow and Allegro hands, quadcopter, cart-pole, humanoid, ant
- **Definition files:** ManagerBasedRLEnvCfg or DirectRLEnv config classes under source/isaaclab_tasks, registered with gym.register; robots as USD; terrains from isaaclab/terrains/terrain_generator.py with height_field/hf_terrains.py and trimesh/mesh_terrains.py; events for pushes and randomization
- **Assets come from:** procedural terrains; vendor robot USD

Config classes under `source/isaaclab_tasks/`, registered with gym.register: scene (robot USD, terrain, sensors), observation groups, actions, commands, reward terms, termination terms (time-out, base contact), events (push by velocity, mass and friction randomization), curriculum. Terrain: `source/isaaclab/isaaclab/terrains/terrain_generator.py` tiles `height_field/hf_terrains.py` and `trimesh/mesh_terrains.py` sub-terrains by difficulty (`terrains/config/rough.py`).

Vendor robots converted to USD on NVIDIA's server (terms not read); procedural terrain.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks (native needs Isaac Sim)*.

1. **Robot.** the same robots exist as MJCF in Menagerie (ANYmal B and C, A1, Go1, Go2, H1, G1, Spot, Cassie, Shadow and Allegro hands).
2. **Arena.** rough terrain as the same family of sub-terrains written by a NumPy script to a height field or boxes.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): the velocity-tracking task of legged_gym: PD position targets, command resampling, the reward terms, base-contact reset.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking error and fall rate scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: Isaac Lab cartpole, manager-based as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 240, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the cart, the rail and the pole.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 32 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: the suite's PPO settings (`agents/rsl_rl_ppo_cfg.py`) in `sandbox.run`, or a linear law; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected about 1 (the cart stays on the rail; the reward column tells policies apart)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

Every manager of the config as data: the action term (effort, scale 100), the two observation terms, the two
reset events with their ranges, five reward terms with weights, two terminations, decimation and episode length.

#### Leaves out

The USD asset and PhysX (licence-gated engine: this is the *equivalent task* on MuJoCo); 4,096 copies on a GPU;
the camera, direct-workflow and showcase variants; the Isaac Lab config classes themselves (`specs/isaac-lab-
task.md`).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/isaac-lab/`.

## Checks

Sim-to-sim, the field's own test: a policy trained in Isaac Lab on ANYmal C rough terrain walks in our MuJoCo rebuild with tracking error within 20 % and no more falls over 1,000 episodes.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** Isaac Lab task set cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/isaac-sim/IsaacLab
- Paper: https://arxiv.org/abs/2301.04195
- Licence of code: BSD-3-Clause (isaaclab_mimic Apache-2.0)
- Licence of assets: USD assets on NVIDIA's Nucleus server under NVIDIA terms (not read); Isaac Sim itself is licence-gated for some uses
- Licence of data: none
- Files read: `README.md`; `LICENSE`; `tree: source/isaaclab/isaaclab/terrains/`

Open route: mjlab or MuJoCo Playground on MuJoCo Warp, both Apache-2.0.

## Not available yet

- Isaac Lab exporter: env cfg classes and robot USD from MJCF, for native Isaac loading (format exporter, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).

What it needs, in one line: Isaac Lab exporter: env cfg classes and robot USD from MJCF, for native Isaac loading; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
