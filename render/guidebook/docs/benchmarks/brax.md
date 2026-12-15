---
name: brax
title: Brax environments
description: The Gym MuJoCo eleven rewritten as pure JAX functions so thousands of copies step on one accelerator; Apache-2.0; 3,279 stars.
aliases: brax, differentiable GPU physics envs
systems: humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: Apache-2.0 (code); Apache-2.0 (MJCF in brax/envs/assets) (assets); none (data)
---
# Brax environments

## What it measures

The Gym MuJoCo eleven rewritten as pure JAX functions so thousands of copies step on one accelerator; Apache-2.0; 3,279 stars. Since 2024 its default physics is MJX.

- **Tasks:** 11
- **Success check:** summed reward as the Gym tasks; done flag in the State
- **Observations:** state vector (joint positions, velocities, sensors)
- **Actions:** continuous torques
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** Brax pipelines (generalized, positional, spring) and MJX, in JAX
- **Scenes:** 11
- **Objects:** 0
- **Robots:** ant, half cheetah, hopper, humanoid, humanoid standup, inverted pendulums, pusher, reacher, swimmer, walker2d
- **Definition files:** brax/envs/<name>.py (a PipelineEnv with reset and step as pure JAX functions) and brax/envs/assets/<name>.xml in MJCF
- **Assets come from:** hand-made

`brax/envs/<name>.py`: a `PipelineEnv` with `reset(rng)` and `step(state, action)` returning a `State` (pipeline state, obs, reward, done, metrics); model in `brax/envs/assets/<name>.xml` (MJCF).

Hand-made MJCF, Apache-2.0.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** the same MJCF as the Gymnasium task.
2. **Arena.** a plane.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): the Gymnasium form of the task; the reward and done rule are the same arithmetic.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes the mean return scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: Brax `inverted_pendulum` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 100, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the cart on the rail with the pole up.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 20 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: a linear state feedback law on the four states; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected under 0.05) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The model (copied; Brax's `custom` numerics kept, MuJoCo ignores them), 25 Hz control, the action map to the
control range, reset noise 0.01, reward 1 a step, the 0.2 rad end rule.

#### Leaves out

The **functional form**: Brax's `reset(rng)` and `step(state, action)` are pure JAX functions over MJX, vmapped
by the trainer (the build list); the spring and positional backends; the other tasks.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/brax/`.

## Checks

Same XML and action sequence through MJX and through MuJoCo C agree within MJX's stated tolerance; returns of one trained policy differ by under 5 % between the two.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** Brax environments cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/google/brax
- Paper: https://arxiv.org/abs/2106.13281
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 (MJCF in brax/envs/assets)
- Licence of data: none
- Files read: `tree: brax/envs/*.py and brax/envs/assets/*.xml`; `README (first 5,000 characters)`

## Not available yet

- Functional JAX environment output (pure reset and step on MJX) for Brax and Playground trainers (format exporter, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).

What it needs, in one line: Functional JAX environment output (pure reset and step on MJX) for Brax and Playground trainers; GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
