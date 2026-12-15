---
name: robosuite
title: robosuite
description: The MuJoCo manipulation framework under LIBERO, robomimic, MimicGen, RoboCasa and DexMimicGen (ARISE, MIT, 2,739 stars, active Dec 2026).
aliases: modular arm sim
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); MIT in repo (hand-made + some bullet_data) (assets); n/a (data)
---
# robosuite

## What it measures

The MuJoCo manipulation framework under LIBERO, robomimic, MimicGen, RoboCasa and DexMimicGen (ARISE, MIT, 2,739 stars, active Dec 2026). Its own benchmark is small: 13 tasks (Lift, Stack, NutAssembly, PickPlace, Door, Wipe, ToolHang, and five two-arm tasks) across many robots.

- **Tasks:** 13
- **Success check:** _check_success method in each env class (e.g. cube height over table)
- **Observations:** cameras + proprio + object state (observables)
- **Actions:** OSC pose, joint, whole-body composite controllers
- **Language instructions:** no
- **Demonstrations:** none in repo (robomimic holds them)

## Environment

- **Engine:** MuJoCo
- **Scenes:** 5 arena XMLs
- **Objects:** 47 object files
- **Robots:** Panda, Sawyer, IIWA, Jaco, Kinova3, UR5e, Baxter, GR1, Tiago, Spot arm and others
- **Definition files:** env class in robosuite/environments/manipulation/*.py: _load_model builds Arena (models/arenas/*.py + assets/arenas/*.xml) + robots + MujocoObjects into ManipulationTask, UniformRandomSampler resets (utils/placement_samplers.py), _setup_observables, reward, _check_success
- **Assets come from:** hand-made

One Python class per task in `robosuite/environments/manipulation/*.py`:
- `_load_model` builds an `Arena` (`models/arenas/table_arena.py` over `models/assets/arenas/*.xml`), the robot models, and `MujocoObject`s (procedural `BoxObject`, or XML objects from `models/assets/objects/`), merged by `ManipulationTask` (`models/tasks/manipulation_task.py`) into one MJCF.
- Resets: `UniformRandomSampler` / `SequentialCompositeSampler` in `utils/placement_samplers.py` (x, y ranges, rotation, reference surface).
- `_setup_observables` (cameras, proprioception, object state), `reward`, and `_check_success` (a geometric test, for example cube height above the table).
- Actions go through composite controllers (operational-space pose by default).
- Robots: `models/assets/robots/` (523 files), grippers 230, bases 26.

Hand-made MJCF in the repository under MIT, plus a few PyBullet-data models (`models/assets/bullet_data`).

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files* for objects and arenas; the task itself is a Python class.
1. A model writes the task class (about 150 lines following `lift.py`).
2. Objects: `cad.build` → `mesh.collision` → object MJCF with robosuite's required sites; arena XML written directly.
3. `physics.run` on the merged scene (robosuite can dump it with `model.get_xml()`; without robosuite, assemble arena + Menagerie robot + objects by hand) and `physics.measure` for stability.
4. Note the image refuses a second simulator, and robosuite pulls none, but it is not installed. Verifier: the `_check_success` expression re-stated over MuJoCo body positions in `hidden/verify.py`; `physics.control` steps a submitted policy or action file.
5. Hidden instances: forks with other sampler seeds, masses or textures.

### Worked example: robosuite `Lift` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 50 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: OSC_POSE (7-D: delta position, delta axis-angle, gripper) at 20 Hz.

#### Covers

table size and height; cube start box (x, y in +-0.03 m, any yaw, z offset 0.01); success when the cube centre is more than 0.04 m above the table top; control 20 Hz, horizon 1000.

#### Leaves out

the cube size draw (0.020 to 0.022 m half-extent: a geom-size model edit, fixed at 0.021 here); the operational-space controller, so actions are joint targets and not action-compatible; the dense reward; robosuite's robot and gripper swap; camera pose of `agentview`.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/robosuite/`.

## Checks

Replay robomimic proficient-human demonstrations for Lift, Can and Square (200 each) from their stored states: success within 3 points of robosuite replay. Then the robomimic BC-RNN checkpoints on 50 episodes x 3 seeds: within the papers' reported spread (about 4 points).

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with robosuite installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/ARISE-Initiative/robosuite
- Paper: arxiv.org/abs/2009.12293
- Licence of code: MIT
- Licence of assets: MIT in repo (hand-made + some bullet_data)
- Licence of data: n/a
- Files read: `robosuite/environments/manipulation/lift.py`; `robosuite/models/arenas/table_arena.py`; `robosuite/utils/placement_samplers.py`

## Not available yet

- No harness image holds robosuite, so the class cannot be import-tested in place.
- No exporter for robosuite object and arena XML conventions.
- Operational-space controller parity: `physics.control` takes actuator controls; an OSC layer matching robosuite's gains is needed for action-compatible evaluation.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: End-effector action layer on physics.control: operational-space and IK controllers matching suite gains

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
29. Suite runtime images outside the engine's interpreter (robosuite, LIBERO, ManiSkill, Meta-World each in its own venv) ... (verifier, effort M)
