---
name: myosuite
title: MyoSuite and MyoChallenge
description: Musculoskeletal control on MuJoCo: finger, elbow, hand, arm, leg and full-body models driven by muscle excitations, plus the yearly MyoChallenge tasks (Baoding balls, die reorient, relocate, bimanual, chase tag, soccer, table tennis, prosth
aliases: musculoskeletal control, myosuite
systems: human-body-and-biomechanics
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data, reinforcement-learning-policy
licence: Apache-2.0 (code); myo_sim musculoskeletal models, Apache-2.0 by the repository's statement (pinned PyPI release; licence file not read) (assets); MuscleMimic motion sets (terms not read) (data)
---
# MyoSuite and MyoChallenge

## What it measures

Musculoskeletal control on MuJoCo: finger, elbow, hand, arm, leg and full-body models driven by muscle excitations, plus the yearly MyoChallenge tasks (Baoding balls, die reorient, relocate, bimanual, chase tag, soccer, table tennis, prosthetic-leg run). Apache-2.0; 1,322 stars; v3 adds mjlab and MJX backends.

- **Tasks:** unclear
- **Success check:** each env's reward dict has a 'solved' term (pose or object within a threshold) and a 'done' term; success rate is the mean of solved (env files under myosuite/envs/myo/)
- **Observations:** joint and muscle state (length, velocity, force, activation)
- **Actions:** muscle excitations in [0, 1]
- **Language instructions:** no
- **Demonstrations:** baseline policies on Hugging Face; MuscleMimic motions

## Environment

- **Engine:** MuJoCo (muscle actuators); mjlab and MJX backends
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** MyoFinger, MyoElbow, MyoHand, MyoArm, MyoLeg, full-body MyoSkeleton, OSL prosthetic leg
- **Definition files:** Gymnasium env ids over MJCF with muscle and tendon elements; v3 adds a compact task spec and feature wrappers for fatigue, sarcopenia, motor noise
- **Assets come from:** hand-made from biomechanics models

Gymnasium ids over MJCF with `muscle` actuators and tendons from `myo_sim`; each environment's reward dict carries `solved` (pose or object inside a threshold) and `done`; conditions such as fatigue and sarcopenia are wrappers. v3 describes a task by a compact spec.

Models built from published biomechanics models, in `myo_sim`.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*.

1. **Robot.** `myo_sim` MJCF as inputs (MuJoCo's muscle model is native, so `physics.run` steps it).
2. **Arena.** objects from `cad.build` and `mesh.collision`.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): excitations in [0, 1], the `solved` threshold and reward terms as code.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes the solved rate scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: MyoSuite `myoElbowPose1D6MRandom-v0` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`, and the carried files `env/assets/myo_sim/elbow/myoelbow_1dof6muscles.xml` (see Leaves out).
2. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the arm with its six muscle tendons.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 50 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`, `target`); `world_change` stores it.
4. `sandbox.run`: a proportional law: flexors on when below the target, extensors on when above; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected about 0.15 (targets near rest)) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

A muscle-driven model stepped as it is (MuJoCo muscle actuators with activation state), the random target, the
four reward terms and the solved rule.

#### Leaves out

The model file and its meshes (carried, Apache-2.0); fatigue and sarcopenia variants; the hand, leg and full-
body tasks and the MyoChallenge tasks; the suite's new mjlab back end.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/myosuite/`.

## Checks

MyoSuite's released baseline policy on a finger or elbow pose task reaches the same solved rate in our environment over 100 episodes.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (baseline policies on Hugging Face; MuscleMimic motions), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with MyoSuite and MyoChallenge installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/MyoHub/myosuite
- Paper: https://arxiv.org/abs/2205.13600
- Licence of code: Apache-2.0
- Licence of assets: myo_sim musculoskeletal models, Apache-2.0 by the repository's statement (pinned PyPI release; licence file not read)
- Licence of data: MuscleMimic motion sets (terms not read)
- Files read: `README.md`; `tree: myosuite/envs/myo/`

## Not available yet

- Musculoskeletal model source and muscle-condition wrappers (fatigue, weakness) for muscle-actuated tasks (asset source, S).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).

What it needs, in one line: Musculoskeletal model source and muscle-condition wrappers (fatigue, weakness) for muscle-actuated tasks; Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl)

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
23. Multi-agent and human-in-scene packages: several robots or a scripted human in one env (per-agent robot.json, shared ... (operation, effort M)
33. Muscle-actuated models: MuJoCo muscle actuators and tendons kept through the package and rbenv (operation, effort S)
