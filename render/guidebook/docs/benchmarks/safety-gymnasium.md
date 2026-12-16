---
name: safety-gymnasium
title: Safety-Gymnasium
description: The safe-RL benchmark: a point, car, racecar, ant or doggo must reach goals, press buttons, push boxes, circle or run while a separate cost counts hazard, vase, pillar and gremlin contacts; three difficulty levels a task; plus speed-limited
aliases: safe RL, safety gymnasium
systems: 
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, reinforcement-learning-policy
licence: Apache-2.0 (code); Apache-2.0 XML (point, car, racecar, ant, doggo); vision-task building meshes not read (assets); none (data)
---
# Safety-Gymnasium

## What it measures

The safe-RL benchmark: a point, car, racecar, ant or doggo must reach goals, press buttons, push boxes, circle or run while a separate cost counts hazard, vase, pillar and gremlin contacts; three difficulty levels a task; plus speed-limited Gym robots, vision tasks and an Isaac Gym set. Apache-2.0; 604 stars.

- **Tasks:** unclear
- **Success check:** reward and a separate cost signal each step; cost counts hazard, vase, pillar and gremlin contacts, or speed over a limit (tasks/safe_navigation/<task>/<task>_level{0,1,2}.py, safe_velocity/*.py); scored as return against a cost budget
- **Observations:** lidar-style pseudo-sensors, proprioception; vision variants
- **Actions:** continuous
- **Language instructions:** no
- **Demonstrations:** none

## Environment

- **Engine:** MuJoCo (Isaac Gym for the safe_isaac_gym tasks)
- **Scenes:** unclear
- **Objects:** unclear
- **Robots:** point, car, racecar, ant, doggo, Gym MuJoCo robots for velocity tasks, Fetch (safe_vla)
- **Definition files:** an agent XML (assets/xmls/*.xml) + a task class per level that places geoms procedurally (builder.py, world.py compose the MJCF at reset)
- **Assets come from:** procedural layouts over hand-made agents

`safety_gymnasium/tasks/safe_navigation/<task>/<task>_level{0,1,2}.py` configure which objects appear; `builder.py` and `world.py` compose the MJCF at reset from an agent XML (`assets/xmls/point.xml`, `car.xml`, `racecar.xml`, `ant.xml`, `doggo.xml`) and randomly placed geoms. `step` returns reward and cost; lidar is computed, not rendered.

Hand-made agents, procedural layouts, Apache-2.0.

## Build it in Render Box

Verdict: **with small additions**. `with small additions`.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*.

1. **Robot.** write the point, car or doggo MJCF as a program.
2. **Arena.** a layout sampler in the script: hazard discs, vases, pillars, a goal, with a keep-out distance.
3. **Stability.** `physics.run` with `count` seeded starts and `measures` penetration, energy, limits, speed; `physics.batch` for thousands of starts (fall test), frames for a look.
4. **Environment.** A `gymnasium.Env` written by the agent and stepped in `sandbox.run` (`/opt/tools/gfx/bin/python`, MuJoCo 4.1, Gymnasium 1.4, 16 cores): reward for progress to the goal, cost 1 a step inside a hazard or touching an obstacle, pseudo-lidar from positions.
5. **Verifier.** `hidden/verify.py` replays a submitted policy or action file on hidden seeds and instances (forks with other masses, terrain seeds or targets) and writes return and cost against the budget of 25 scaled to [0, 1]; `render ale export`, `render ale lint`.

### Worked example: Safety-Gymnasium `SafetyPointGoal1-v0` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/eval.json, hidden/verify.py, ale/task.json,
   ale/instruction.md, solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 1000, measures: [penetration, energy, limits, speed], frames: 4}`:
   the model loads, stays finite under zero control, and the picture shows the point, the goal and eight hazard discs.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `env/reset.json`,
   draws 20 rows with seed 0 and writes `hidden/episodes.npz` (`qpos`, `qvel`, `goals` [20, 2], `hazards` [8, 2]); `world_change` stores it.
4. `sandbox.run`: a go-to-goal law with a repulsive term around hazards; and PPO-Lagrangian from the suite's baselines; exported to `hidden/reference/policy.onnx` with its score and interval.
   Then `hidden/verify.py` on a zero policy (expected 0) and on the reference.
5. `world_export`, `render ale export task.rwb`, `render ale lint`.

#### Covers

The agent's joints and two actuators, the placement rule (uniform in the extents with keepouts), eight hazards
as sites, the vase as a free body, progress and goal reward, the hazard cost, goal redraw.

#### Leaves out

The suite's composer (`builder.py`, `world.py` build the MJCF at reset from the task's object list: here the
result is written once and objects move by model edits); car, racecar, doggo and ant agents; button, push,
circle and race tasks; levels 0 and 2; the vision observations.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/safety-gymnasium/`.

## Checks

A random policy and a PPO-Lagrangian run give return and cost curves of the published shape on Goal level 1.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with Safety-Gymnasium installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/PKU-Alignment/safety-gymnasium
- Paper: https://arxiv.org/abs/2310.12567
- Licence of code: Apache-2.0
- Licence of assets: Apache-2.0 XML (point, car, racecar, ant, doggo); vision-task building meshes not read
- Licence of data: none
- Files read: `tree: safety_gymnasium/tasks/ and assets/xmls/`; `README (first 5,000 characters)`

## Not available yet

- Cost signal and constraint budget beside reward in the environment package and verifier (safe RL) (verifier, S).
- Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world (format exporter, M).
- Closed-loop rollouts at scale: policy, reward and termination inside batched stepping (physics.batch holds ctrl) (scale, M).
- GPU for a training script: MJX, Warp and torch are reached only through fixed operations; sandbox.run is CPU (scale, M).

What it needs, in one line: Cost signal and constraint budget beside reward in the environment package and verifier (safe RL); Environment object: generated Gymnasium reset, step, reward and termination class with registration, from a world

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
