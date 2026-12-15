---
name: gymnasium-mujoco
title: Gymnasium MuJoCo (Ant, HalfCheetah, Hopper, Walker2d, Humanoid, ...)
description: The eleven MuJoCo tasks every continuous-control paper reports (Ant, HalfCheetah, Hopper, Walker2d, Humanoid, HumanoidStandup, Swimmer, Reacher, Pusher, two inverted pendulums).
aliases: classic locomotion, gymnasium mujoco
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: MIT (code); MIT (XML models in gymnasium/envs/mujoco/assets) (assets); none (data)
---
# Gymnasium MuJoCo (Ant, HalfCheetah, Hopper, Walker2d, Humanoid, ...)

## What it measures

The eleven MuJoCo tasks every continuous-control paper reports (Ant, HalfCheetah, Hopper, Walker2d, Humanoid, HumanoidStandup, Swimmer, Reacher, Pusher, two inverted pendulums). Code and models MIT; 12,916 stars.

- **Tasks:** 11
- **Success check:** no success flag: summed reward (forward velocity minus control cost plus healthy bonus); terminated when unhealthy, e.g. Ant torso z outside [0.2, 1.0] (gymnasium/envs/mujoco/ant_v5.py)
- **Observations:** state vector (joint positions, velocities, sensors)
- **Actions:** continuous torques
- **Language instructions:** no
- **Demonstrations:** none here; D4RL and Minari hold the offline sets

## Environment

- **Engine:** MuJoCo
- **Scenes:** 11
- **Objects:** 0
- **Robots:** ant, half cheetah, hopper, walker2d, humanoid, humanoid standup, swimmer, reacher, pusher, inverted pendulum, inverted double pendulum
- **Definition files:** one XML in assets/ and one <name>_v5.py subclass of MujocoEnv (mujoco_env.py); v5 takes xml_file, frame_skip, reward weights, healthy ranges and reset_noise_scale as arguments
- **Assets come from:** hand-made

`gymnasium/envs/mujoco/assets/<robot>.xml` (primitives only, no meshes) and `gymnasium/envs/mujoco/<robot>_v5.py`, a `MujocoEnv` subclass. v5 takes `xml_file`, `frame_skip`, reward weights, `healthy_z_range`, `terminate_when_unhealthy` and `reset_noise_scale` as arguments, so a new robot is a new XML passed to the existing class. Reward: forward velocity minus control cost plus a healthy bonus. Termination: unhealthy (Ant: torso z outside [0.2, 1.0]). No success flag; the score is the episode return.

Hand-made models in the repository, MIT.

## Build it in Render Box

Verdict: **today**. `today`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. **Robot.** write the MJCF as a program (capsules, hinges, motors; about 100 lines) or edit a carried one; no meshes needed.
2. **Arena.** a plane; nothing else.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): Gymnasium is in the image, so the agent can also pass its XML to the suite's own v5 class by `xml_file` (unproven: probe that the MuJoCo environments import there).
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes the mean return scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: Gymnasium MuJoCo `Hopper-v5` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the hopper standing on the plane.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 20 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: a PPO or SAC policy trained in `sandbox.run` on the same files (CPU, 16 cores; about 1e6 steps); exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected under 0.02 (it falls in a few steps)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The model (copied whole), frame skip 4, reset noise 5e-3, the 11-D observation with velocity clipping, the three
reward terms and the health rule that ends the episode.

#### Leaves out

The other ten tasks of the family (each is one XML and one reward in the same form); `render_mode` and the
`info` keys; the v2 to v4 variants.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/gymnasium-mujoco/`.

## Checks

Zero-action and random-action returns over 100 seeds match the original XML's within noise when our XML is the original; for a new robot, a published PPO or SAC configuration reaches a rising return on CPU in the same step budget order.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with Gymnasium MuJoCo (Ant, HalfCheetah, Hopper, Walker2d, Humanoid, ...) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Farama-Foundation/Gymnasium
- Paper: https://arxiv.org/abs/2407.17032
- Licence of code: MIT
- Licence of assets: MIT (XML models in gymnasium/envs/mujoco/assets)
- Licence of data: none
- Files read: `gymnasium/envs/mujoco/ant_v5.py`; `tree: gymnasium/envs/mujoco/assets/*.xml`

## Not available yet

- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
