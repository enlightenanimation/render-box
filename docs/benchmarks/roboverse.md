---
name: roboverse
title: RoboVerse (MetaSim)
description: A layer that states a task once and runs it on many simulators (Berkeley, PKU and others, 2025; Apache-2.0; 1,891 stars, active Dec 2026).
aliases: roboverse, unified multi-simulator platform
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); aggregated from source suites (mixed); HF download (assets); aggregated, mixed (data)
---
# RoboVerse (MetaSim)

## What it measures

A layer that states a task once and runs it on many simulators (Berkeley, PKU and others, 2025; Apache-2.0; 1,891 stars, active Dec 2026). Backends in `packages/metasim/metasim/sim/`: `mujoco`, `mjx`, `newton`, `isaacsim`, `isaacgym`, `sapien`, `genesis`, `pybullet`, `pyrep`, `blender`. Task packs in `roboverse_pack/tasks/`: `libero` (552 files), `maniskill`, `rlbench`, `robotwin`, `humanoid_bench`, `beyondmimic`, `mjlab`, and others. It claims about 1,000 tasks migrated from the older suites.

- **Tasks:** 1000
- **Success check:** per-task checker objects (metasim checkers)
- **Observations:** unified
- **Actions:** unified
- **Language instructions:** yes
- **Demonstrations:** 10M+ transitions migrated

## Environment

- **Engine:** multi-engine: Isaac Lab, MuJoCo, SAPIEN, Genesis, PyBullet, MJX
- **Scenes:** aggregated
- **Objects:** 5.5K assets claimed
- **Robots:** many
- **Definition files:** task config classes in roboverse_pack/tasks/<suite>/ (libero, rlbench, maniskill, calvin, metaworld...) over a simulator-agnostic scenario config (packages/metasim/metasim/sim/*)
- **Assets come from:** migrated

- A scenario config: `metasim/scenario/{scenario,scene,objects,robot,cameras,lights,simulator_params}.py`. Objects are declared with a file per format (MJCF, URDF, USD) and physical properties; the backend picks the one it reads.
- A task class per pack with checker objects for success.
- The LIBERO pack has a second, simpler form, the *native bundle*: `roboverse_pack/tasks/libero/native_bundles/<task>/` holds exactly three files: `model.xml` (the whole MJCF scene), `init.npz` (start states) and `goal.json` (the BDDL goal as a list, for example `[["Turnon",["flat_stove_1"]],["On",["moka_pot_1","flat_stove_1_cook_region"]]]`). `_native_util.py` evaluates In, On, Open, Close and Turnon from the MuJoCo state with no LIBERO or robosuite installed.

Migrated from the source suites, kept on Hugging Face (`RoboVerseOrg/roboverse_data`); each keeps its source licence, so the set is mixed.

## Build it in Render Box

Verdict: **with small additions**. with small additions. Through MetaSim, one exporter reaches Isaac, SAPIEN, Genesis and PyBullet users without Render Box running those engines.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*, and the cheapest native target found in this family. A Render Box world already holds an MJCF, start states and a success rule; the native bundle is those three things under fixed names.
1. Build the scene MJCF (`cad.build`, `mesh.collision`, Menagerie robot).
2. `physics.run` from sampled starts; save the settled states as `init.npz`.
3. Write `goal.json` from the task's predicates.
4. For the general scenario form, also emit a URDF and a USD per object so the PhysX and Isaac backends can load it.
5. The same folder is the hidden side of an ALE export; `verify.py` is the predicate check.

### Worked example: RoboVerse `stack_cube` (MetaSim task; also the native bundle form) as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 100 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": false}` on the carried model's actuators. Original: joint position targets by joint name (MetaSim's action is a dict of `dof_pos_target`).

#### Covers

the scenario (two cubes, sizes, masses, robot) and the checker: `RelativeBboxDetector` with relative position (0, 0, 0.04), bounds +-0.02 m, base orientation ignored; 250 steps.

#### Leaves out

the start states, which the original reads from `roboverse_data/trajs/maniskill/stack_cube/v2/franka_v2.pkl.gz` (drawn here as ManiSkill draws them); the other backends (the same task on Isaac, SAPIEN, Genesis, Newton); the dense-reward variant; the release test (ManiSkill's own StackCube also asks that the cube is not grasped and is static).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/roboverse/`.

## Checks

Load one emitted bundle with MetaSim's MuJoCo handler and with ours; replay a recorded action file from each start state: final qpos difference under 1e-4 and the same goal verdict on 50 of 50.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (10M+ transitions migrated), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with RoboVerse (MetaSim) installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/RoboVerseOrg/RoboVerse
- Paper: arxiv.org/abs/2504.18904
- Licence of code: Apache-2.0
- Licence of assets: aggregated from source suites (mixed); HF download
- Licence of data: aggregated, mixed
- Files read: `roboverse_pack/tasks/libero/native_bundles`; `packages/metasim/metasim/sim`

## Not available yet

- A writer for the bundle's exact array names in `init.npz` (read `libero_base.py` first).
- MJCF-to-URDF and MJCF-to-USD writers for the non-MuJoCo backends.
- A predicate library shared with the BDDL suites.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
