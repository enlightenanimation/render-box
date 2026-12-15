---
name: dm-control-suite
title: DeepMind Control Suite
description: 18 domains (cartpole, walker, cheetah, hopper, humanoid, quadruped, dog, fish, swimmer, finger, reacher, manipulator, stacker and others) with several tasks each; Apache-2.0; 4,754 stars.
aliases: continuous control, dm control suite
systems: humanoid, quadruped-and-legged-robot
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: Apache-2.0 (code); Apache-2.0 (MJCF models in the repository) (assets); none (data)
---
# DeepMind Control Suite

## What it measures

18 domains (cartpole, walker, cheetah, hopper, humanoid, quadruped, dog, fish, swimmer, finger, reacher, manipulator, stacker and others) with several tasks each; Apache-2.0; 4,754 stars. Rewards lie in [0, 1], episodes run 1,000 steps, so every task scores out of 1,000.

- **Tasks:** unclear
- **Success check:** no success flag: reward in [0,1] each step from rewards.tolerance, episode return out of 1000 (dm_control/suite/<domain>.py get_reward)
- **Observations:** state vector (joint positions, velocities, sensors); pixels by wrapper
- **Actions:** continuous, every actuator in [-1, 1]
- **Language instructions:** no
- **Demonstrations:** none in the suite; offline sets elsewhere (V-D4RL, ExORL)

## Environment

- **Engine:** MuJoCo
- **Scenes:** 18
- **Objects:** 0
- **Robots:** cartpole, acrobot, cheetah, walker, hopper, humanoid, quadruped, dog, fish, swimmer, finger, reacher, manipulator, stacker
- **Definition files:** one MJCF file and one Python module a domain in dm_control/suite/ (18 XML files read in the tree); a task is a Task class with initialize_episode, get_observation, get_reward; registry tags benchmarking, easy, hard
- **Assets come from:** hand-made

`dm_control/suite/<domain>.xml` and `dm_control/suite/<domain>.py`. A task function (walker.walk) builds a `Physics` and a `Task` whose `initialize_episode` randomizes joints, `get_observation` returns a dict and `get_reward` multiplies rewards.tolerance terms (walker: torso height above 1.2 m, upright, speed 1 or 8 m/s). `suite/__init__.py` tags tasks `benchmarking`. No termination, no success flag.

Hand-made MJCF, Apache-2.0, in the repository.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks (native with a second interpreter)*.

1. **Robot.** write the MJCF as a program; the suite's own XML also loads unchanged in `physics.run`.
2. **Arena.** a plane or the domain's own floor.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): the reward as products of tolerance terms (a ten-line function the agent writes once), fixed 1,000-step horizon, no termination.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes return divided by 1,000 scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: DeepMind Control Suite `cartpole` `swingup` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 200, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the cart on its rail with the pole hanging.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 10 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`); `world_change` stores it.
4. `sandbox.run`: an energy swing-up followed by a linear balance law (the task has a known scripted solution); exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected near 0.03) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The model (copied; the three shared include files replaced by inline materials), RK4 at 0.01 s, the swing-up
start (pole down, 0.01 noise), the 5-D observation, the smooth reward term by term, 1,000 steps.

#### Leaves out

`balance`, the sparse variants and the two- and three-pole tasks (same file, another start and reward); the
`dm_env` TimeStep interface (rank 2's adapter); pixel observations of the wrapper.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/dm-control-suite/`.

## Checks

Feed one action sequence to dm_control (outside Render Box) and to our environment from the same start state: qpos agrees to 1e-9 and reward to 1e-6 a step, since both run the same MuJoCo on the same XML.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with DeepMind Control Suite installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/google-deepmind/dm_control
- Paper: https://arxiv.org/abs/1801.00690
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 (MJCF models in the repository)
- Licence of data: none
- Files read: `dm_control/suite/__init__.py`; `dm_control/suite/walker.py`; `tree: dm_control/suite/*.xml`

## Not available yet

- dm_control output (Task over MJCF, dm_env TimeStep) in a second interpreter; the image refuses dm-control beside MuJoCo (format exporter, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

What it needs, in one line: dm_control output (Task over MJCF, dm_env TimeStep) in a second interpreter; the image refuses dm-control beside MuJoCo; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
