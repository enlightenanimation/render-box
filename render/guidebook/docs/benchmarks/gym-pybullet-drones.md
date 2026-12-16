---
name: gym-pybullet-drones
title: gym-pybullet-drones
description: The most used open quadrotor RL environment: Crazyflie 2.x in PyBullet with drag, ground effect and downwash, single and multi-agent, with PID controllers.
aliases: gym pybullet drones, quadrotor control
systems: drone-and-aerial-vehicle
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation
licence: MIT (code); MIT (Crazyflie 2.x and racer URDFs) (assets); none (data)
---
# gym-pybullet-drones

## What it measures

The most used open quadrotor RL environment: Crazyflie 2.x in PyBullet with drag, ground effect and downwash, single and multi-agent, with PID controllers. MIT; 2,240 stars.

- **Tasks:** 4
- **Success check:** HoverAviary: reward from distance to a target hover point, terminated within a small radius, truncated on tilt or leaving bounds (envs/HoverAviary.py _computeReward, _computeTerminated, _computeTruncated)
- **Observations:** kinematic state (position, quaternion, velocities, RPMs) or RGB, depth, segmentation
- **Actions:** motor RPMs, one-dimensional thrust, velocity targets or PID position targets
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** PyBullet
- **Scenes:** 1
- **Objects:** 0
- **Robots:** Crazyflie 2.x (cf2x, cf2p), racer
- **Definition files:** envs/BaseAviary.py holds the physics (drag, ground effect, downwash as extra forces each step) and loads assets/*.urdf; BaseRLAviary defines spaces; task aviaries (HoverAviary, MultiHoverAviary, VelocityAviary, CtrlAviary, BetaAviary) add reward and termination
- **Assets come from:** hand-made

`gym_pybullet_drones/envs/BaseAviary.py` loads `assets/cf2x.urdf` and applies `_physics`, `_groundEffect`, `_drag`, `_downwash` or explicit `_dynamics` each physics step (`PYB_FREQ` over `CTRL_FREQ`); `BaseRLAviary` sets action types (RPM, one-dimensional, velocity, PID) and observations (kinematic or RGB). `HoverAviary`: reward `max(0, 2 - distance^4)` to the point (0, 0, 1), truncated beyond 1.5 m sideways, 2 m up, 0.4 rad tilt or 8 s.

Hand-made URDF, MIT.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** Menagerie `bitcraze_crazyflie_2` (or `skydio_x2`) in MJCF.
2. **Arena.** empty space, or gates and obstacles as boxes.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): motor speeds to thrust and torque by the published coefficients, drag and ground effect as forces written to `xfrc_applied` each step, the hover reward and truncation box.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes distance-based return scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: gym-pybullet-drones `hover-aviary-v0` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 480, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the drone on the floor under the target marker.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 20 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: a PID position controller (the repository ships `DSLPIDControl`) wrapped to the RPM action; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected about 0.69 (hover speed keeps it on the floor 0.89 m from the target; the original reward is generous there)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The airframe as a free body with the URDF's mass and inertia, four rotor sites with thrust and reaction torque,
the RPM action map, rates, target, reward and end rules.

#### Leaves out

PyBullet itself and the suite's drag, ground-effect and downwash models; the multi-drone task; vision
observations; the other action types (PID, velocity, one-dimensional).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/gym-pybullet-drones/`.

## Checks

The suite's PID controller flying a hover and a circle gives position traces in our MuJoCo rebuild within 2 cm rms of the PyBullet traces (`measure.trajectory`).

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** gym-pybullet-drones cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/learnsyslab/gym-pybullet-drones
- Paper: https://arxiv.org/abs/2103.02142
- Licence of code: MIT
- Licence of assets: MIT (Crazyflie 2.x and racer URDFs)
- Licence of data: none
- Files read: `tree: gym_pybullet_drones/envs/*.py and assets/*.urdf`; `README (first 5,000 characters)`

## Not available yet

- Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces (engine, S).
- PyBullet in its own interpreter for native loading of Bullet suites; the image refuses pybullet beside MuJoCo (engine, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).

What it needs, in one line: Drone aerodynamics as per-step forces (thrust map, drag, ground effect, downwash); physics.control cannot apply forces; PyBullet in its own interpreter for native loading of Bullet suites; the image refuses pybullet beside MuJoCo

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
26. Robot-coupled deformables: MuJoCo flex cloth and rope tasks now; Newton MPM coupled to a robot for liquids, granular ... (engine, effort L)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
