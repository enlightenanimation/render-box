---
name: loco-mujoco
title: LocoMuJoCo
description: An imitation-learning benchmark: 12 humanoid and 4 quadruped environments (H1, H1v2, G1, Atlas, Talos, Apollo, T1, GR1T2, ToddlerBot, three skeleton models; A1, Go2, ANYmal C, Spot) with retargeted motion capture for each, on MuJoCo, MJX an
aliases: imitation learning for locomotion, loco mujoco
systems: humanoid, quadruped-and-legged-robot, human-body-and-biomechanics
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: MIT (code); robot models from their makers; MyoSkeleton under its own licence (not read) (assets); native LocoMuJoCo clips; LAFAN1 retargeted (source set CC BY-NC-ND 4.0, from memory); AMASS (licence-gated, user downloads) (data)
---
# LocoMuJoCo

## What it measures

An imitation-learning benchmark: 12 humanoid and 4 quadruped environments (H1, H1v2, G1, Atlas, Talos, Apollo, T1, GR1T2, ToddlerBot, three skeleton models; A1, Go2, ANYmal C, Spot) with retargeted motion capture for each, on MuJoCo, MJX and MuJoCo Warp. MIT; 1,517 stars.

- **Tasks:** 16
- **Success check:** imitation: DeepMimic-style tracking reward and trajectory metrics against the reference (Euclidean and dynamic-time-warping distances on joints and sites); termination when the root leaves a height or tilt range
- **Observations:** proprioception; goal from the reference motion
- **Actions:** torques or position targets
- **Language instructions:** no
- **Demonstrations:** thousands of retargeted clips a robot (AMASS, LAFAN1) in its own trajectory format

## Environment

- **Engine:** MuJoCo, MJX and MuJoCo Warp
- **Scenes:** 1
- **Objects:** 0
- **Robots:** Unitree H1, H1v2, G1, Atlas, Talos, Apollo, Booster T1, Fourier GR1T2, ToddlerBot, MyoSkeleton and two skeleton models, A1, Go2, ANYmal C, Spot
- **Definition files:** loco_mujoco/environments/{humanoids,quadrupeds}/<robot>.py and <robot>_mjx.py, MJCF under models/, task factories (ImitationFactory, RLFactory) with dataset configs
- **Assets come from:** hand-made models; retargeted mocap

`loco_mujoco/environments/{humanoids,quadrupeds}/<robot>.py` and `<robot>_mjx.py` over MJCF in `models/`; `task_factories` (`ImitationFactory`, `RLFactory`) take dataset configs (`DefaultDatasetConf`, `LAFAN1DatasetConf`, AMASS). Reward is a DeepMimic-style tracking term; metrics compare the rollout with the reference on joints and sites.

Robot models from their makers. Motions: native clips, LAFAN1 (non-commercial source set, from memory) and AMASS (gated).

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. **Robot.** Menagerie model, or the suite's MJCF.
2. **Arena.** a plane.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): a tracking environment: reference state by time step, tracking reward, termination on height or tilt.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes `measure.trajectory` rms against the reference scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: LocoMuJoCo `UnitreeH1` walking imitation as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`, and the carried files `env/assets/unitree_h1/h1.xml, motions/walk.npz` (see Leaves out).
2. `physics.run {model: env/scene.xml, steps: 2000, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the H1 standing in the first reference pose.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 20 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`, `frame` (start index in the motion)); `world_change` stores it.
4. `sandbox.run`: a tracking policy trained with the suite's own imitation baselines, or a PD law on the reference joints with the root held by the motion's first second (a sanity bound only); exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected under 0.1 (it falls)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The robot's observation layout, action scaling, reference-state initialization from a motion file and an
imitation score against that motion.

#### Leaves out

The motion data (the suite retargets AMASS and LAFAN1, both with their own terms: `open_substitute` is a motion
we record with a walking controller or CMU-derived open clips); the 16 other robots and 12 biomechanical models;
the suite's own metrics (trajectory divergence measures); its MJX mode.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/loco-mujoco/`.

## Checks

Replaying a reference clip kinematically gives zero tracking error by construction; a tracking policy trained in LocoMuJoCo scores the same joint error in our environment over the same clips.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (thousands of retargeted clips a robot (AMASS, LAFAN1) in its own trajectory format), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with LocoMuJoCo installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/robfiras/loco-mujoco
- Paper: https://arxiv.org/abs/2311.02496
- Licence of code: MIT
- Licence of assets: robot models from their makers; MyoSkeleton under its own licence (not read)
- Licence of data: native LocoMuJoCo clips; LAFAN1 retargeted (source set CC BY-NC-ND 4.0, from memory); AMASS (licence-gated, user downloads)
- Files read: `README.md`; `tree: loco_mujoco/environments/`

`measure.trajectory` already scores a motion against a target as a reward; `motion.retarget` serves film figures, not robots.

## Not available yet

- Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial (asset source, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Checked legged, humanoid, hand and drone MJCF with licences (Go1, Go2, ANYmal, Spot, H1, G1, T1, Cassie, Shadow, Allegro, Crazyflie) (asset source, S).

What it needs, in one line: Open reference motions retargeted to robot bodies; AMASS, SMPL and LAFAN1 are gated or non-commercial; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
24. Reference-motion set and retargeting for tracking tasks (open motion capture retargeted to the robot set), with a ... (asset set, effort M)
34. Flight: quadrotor MJCF pack with a thrust and drag model (equivalent tasks) (engine, effort M)
