---
name: mujoco-playground
title: MuJoCo Playground
description: The MuJoCo team's suite for training on GPU and transferring to hardware: DM Control ports, locomotion (Go1, Spot, Barkour, G1, H1, T1, Apollo, Berkeley Humanoid, OP3; 19 registered ids read) and manipulation (Panda, ALOHA, LEAP and Aero ha
aliases: GPU sim-to-real suites
systems: dexterous-hand, bimanual-and-mobile-manipulator, humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: Apache-2.0 (code); per-robot licences from MuJoCo Menagerie (each model folder has its own LICENSE) (assets); none; motion files for tracking tasks (data)
---
# MuJoCo Playground

## What it measures

The MuJoCo team's suite for training on GPU and transferring to hardware: DM Control ports, locomotion (Go1, Spot, Barkour, G1, H1, T1, Apollo, Berkeley Humanoid, OP3; 19 registered ids read) and manipulation (Panda, ALOHA, LEAP and Aero hands). Apache-2.0; 2,397 stars. The 2026 main branch reorganizes into `robots/` and `tasks/` on `reaf-sim`; the RSS 2025 tree is kept under `rss2025/`.

- **Tasks:** unclear
- **Success check:** no success flag for locomotion: weighted reward terms in reward_config.scales; fall termination when the torso up-vector z < 0 (rss2025/.../locomotion/go1/joystick.py _get_termination, _get_reward)
- **Observations:** proprioceptive state with noise; privileged state for the critic; batch-rendered vision variants
- **Actions:** joint position targets at 50 Hz over a 250 Hz simulation (Go1: ctrl_dt 0.02, sim_dt 0.004)
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo MJX and MuJoCo Warp
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** Go1, Spot, Barkour, G1, H1, T1, Apollo, Berkeley Humanoid, OP3, Panda, ALOHA, LEAP hand, Aero hand, SO-101, YAM
- **Definition files:** a class with reset and step in JAX, a default_config ConfigDict (reward scales, noise, pert_config kicks), a randomize.py domain_randomize function, and an MJCF scene per terrain picked by consts.task_to_xml; registry in locomotion/__init__.py (19 locomotion ids read); the 2026 main branch moves to robots/ and tasks/ on reaf-sim
- **Assets come from:** hand-made robot models from Menagerie; rough terrain as a height field in the scene XML

Per task (`rss2025/mujoco_playground/_src/locomotion/go1/joystick.py`): `default_config()` with `ctrl_dt` 0.02, `sim_dt` 0.004, `noise_config`, reward_config.scales and `pert_config` (velocity kicks of 0 to 3 m/s lasting 0.05 to 0.2 s every 1 to 3 s); a class with `reset(rng)` and `step(state, action)` in JAX; `_get_termination` (torso up-vector z below 0); about fifteen `_reward_*` and `_cost_*` terms; `randomize.py` `domain_randomize` for friction, masses and gains; an MJCF scene a terrain chosen by consts.task_to_xml (flat, or a height field). Registry: `locomotion/__init__.py`.

Robot MJCF from MuJoCo Menagerie, a licence a model folder; terrain height fields in the scene XML.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks (native once a JAX environment is emitted)*.

1. **Robot.** a Menagerie model as input files (Go1, G1, T1 and the rest are there by name); check joint axes and limits with `yourdfpy` when starting from URDF.
2. **Arena.** flat plane, or a height-field PNG written by a NumPy script (noise, slopes, stairs) and referenced as an `hfield` asset.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): position-target actions over a PD law, 5 physics steps an action, velocity command sampling, observation noise, the reward terms and the fall rule, with pushes written to `xfrc_applied` in the script.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes tracking error and fall rate scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: MuJoCo Playground `Go1JoystickFlatTerrain` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`, and the carried files `env/assets/go1/go1_mjx_feetonly.xml and its meshes` (see Leaves out).
2. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the Go1 standing in its home pose.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 32 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`, `command`); `world_change` stores it.
4. `sandbox.run`: the suite's PPO settings on the same files (CPU in `sandbox.run`: hours; on MJX with a GPU: minutes); exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected about 0.2 (it stands; zero commands score, moving ones do not)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

Control and physics rates, the PD position controller with action scale, the command ranges, the 16 reward
scales as data, the kick and sensor-noise settings, and a tracking score.

#### Leaves out

MJX and Warp stepping of thousands of copies (the suite's point; the build list); the 14 shaping
terms in the verifier (they train, they do not judge); rough terrain, handstand, getup and the humanoid,
manipulation and Control Suite ports of the same library.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/mujoco-playground/`.

## Checks

Playground's released Go1 joystick policy (ONNX) run in our rebuilt environment tracks commands with the same error and fall rate over 1,000 episodes as in Playground's own; `physics.batch` already steps the same scene at about 1.3 million steps a second for a humanoid on a G4 by the operation's own figure.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with MuJoCo Playground installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/google-deepmind/mujoco_playground
- Paper: https://arxiv.org/abs/2502.08844
- Licence of code: Apache-2.0
- Licence of assets: per-robot licences from MuJoCo Menagerie (each model folder has its own LICENSE)
- Licence of data: none; motion files for tracking tasks
- Files read: `rss2025/mujoco_playground/_src/locomotion/go1/joystick.py`; `rss2025/mujoco_playground/_src/locomotion/__init__.py`; `README.md`

## Not available yet

- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Functional JAX environment output (pure reset and step on MJX) for Brax and Playground trainers (format exporter, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).
- Terrain generator to MJCF: height fields and box terrains (slopes, stairs, stepping stones, gaps, noise) on a difficulty grid (asset source, S).
- Per-row model randomization and timed pushes: mass, friction, gains, delays, external forces (rows vary state only) (engine, M).
- Batched camera rendering for vision policies (thousands of frames a second) (scale, L).

What it needs, in one line: Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl); GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
