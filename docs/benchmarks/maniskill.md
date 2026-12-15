---
name: maniskill
title: ManiSkill 3
description: The most-starred manipulation simulator suite (UCSD and Hillbot, Apache-2.0, 3,585 stars).
aliases: GPU-parallel manipulation, maniskill
systems: fixed-base-arm-and-gripper, dexterous-hand, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); mixed: YCB (CC BY 4.0), PartNet-Mobility (non-commercial terms), ReplicaCAD (CC BY), AI2-THOR assets; downloaded separately (assets); CC BY-NC 4.0 for most demos (data)
---
# ManiSkill 3

## What it measures

The most-starred manipulation simulator suite (UCSD and Hillbot, Apache-2.0, 3,585 stars). About 80 registered tasks: 21 tabletop, plus dexterity, drawing, humanoid, mobile manipulation, quadruped, control, the FMB assembly set and the real-to-sim "digital twins" (the GPU port of SimplerEnv). Thousands of parallel worlds on one GPU, with rendering. Engine: SAPIEN on PhysX 5.

- **Tasks:** 80
- **Success check:** evaluate() returns dict with 'success' tensor per task class
- **Observations:** state, RGB-D, point cloud, segmentation (obs_mode)
- **Actions:** pd_joint_pos, pd_ee_delta_pose and others
- **Language instructions:** no
- **Demonstrations:** motion-planned and RL demos per task, HDF5 replayable

## Environment

- **Engine:** SAPIEN (PhysX 5, GPU)
- **Scenes:** table + ReplicaCAD + AI2-THOR + RoboCasa scene builders
- **Objects:** YCB 78, PartNet-Mobility 1000s
- **Robots:** Panda, Fetch, xArm, WidowX, SO100, Unitree G1/H1, Allegro and ~20 more
- **Definition files:**  at register_env class in mani_skill/envs/tasks/**: _load_agent, _load_scene (ActorBuilder / URDF / MJCF loaders in utils/building), _initialize_episode (batched randomisation), evaluate, compute_dense_reward
- **Assets come from:** scanned set + PartNet-Mobility + hand-made

One class per task, registered by decorator:
- `@register_env("PickCube-v1", max_episode_steps=50)` on a `BaseEnv` subclass (`mani_skill/envs/tasks/tabletop/pick_cube.py`; registry in `mani_skill/utils/registration.py`; a blank form in `mani_skill/envs/template.py`).
- `_load_agent` (robot, `SUPPORTED_ROBOTS`), `_load_scene` (a scene builder such as `TableSceneBuilder`, then actors from `mani_skill/utils/building/`: `actors/common.py`, `actors/ycb.py`, `articulations/partnet_mobility.py`, `urdf_loader.py`, `mjcf_loader.py`).
- `_initialize_episode(env_idx, options)`: batched random poses in torch.
- `evaluate()` returns a dict; `success` there is the success check (PickCube: object within the goal threshold and robot static). `compute_dense_reward` and `_get_obs_extra` complete it.
- Observation and control modes are chosen at gym.make (`obs_mode`, `control_mode`).

YCB (CC BY 4.0), PartNet-Mobility (research terms), ReplicaCAD (CC BY 4.0), AI2-THOR and RoboCasa scene builders, all downloaded by `mani_skill/utils/download_asset.py`. Most demonstrations are CC BY-NC 4.0.

## Build it in Render Box

Verdict: **with small additions**. with small additions (assets native, tasks equivalent); needs an engine only for score parity.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Two forms.
- *Native files for assets*: ManiSkill ships an MJCF loader and a URDF loader, so an object or articulated fixture Render Box makes (`cad.build` → `mesh.collision` → MJCF) is loadable by their code; the task class is Python a model writes from `template.py`.
- *Equivalent tasks* for running: the same scene as one MJCF, stepped with `physics.run`; the parallel form with `physics.batch` (MuJoCo Warp), rows as environments; `evaluate()` re-stated over body poses as the verifier.
Steps: write the task → build assets → settle and measure → write the ManiSkill class and the MJCF twin → export with hidden instances as seeds.

### Worked example: ManiSkill `PickCube-v1` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie franka_emika_panda` (Apache-2.0) into `env/assets/robots/franka_emika_panda/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 100, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 100 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: `pd_joint_delta_pos` by default; `pd_joint_pos` and `pd_ee_delta_pose` are other control modes; control 20 Hz, sim 100 Hz.

#### Covers

cube half-size 0.02; cube start in +-0.1 m with any yaw; goal in +-0.1 m, up to 0.3 m above the cube; success when the cube is within 0.025 m of the goal and every arm joint moves slower than 0.2 rad/s; 50 steps at 20 Hz.

#### Leaves out

GPU-parallel worlds (one world a row here; MuJoCo Warp later); the default delta-joint control mode (targets are absolute here); the dense reward; the other 13 supported robots; `is_grasped` in `evaluate`.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/maniskill/`.

## Checks

Run ManiSkill's motion-planning solution for PickCube, StackCube and PegInsertionSide in SAPIEN and a waypoint expert in our MJCF twin, 100 seeds each: both at or above 95%; then one published PPO state policy retrained on our twin reaches success within 5 points at equal steps. Different engines, so equal difficulty is claimed, not equal numbers.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (motion-planned and RL demos per task, HDF5 replayable), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** ManiSkill 3 cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/mani-skill/ManiSkill
- Paper: arxiv.org/abs/2410.00425
- Licence of code: Apache-2.0
- Licence of assets: mixed: YCB (CC BY 4.0), PartNet-Mobility (non-commercial terms), ReplicaCAD (CC BY), AI2-THOR assets; downloaded separately
- Licence of data: CC BY-NC 4.0 for most demos
- Files read: `mani_skill/envs/tasks/tabletop/pick_cube.py`; `mani_skill/utils/building/mjcf_loader.py`; `mani_skill/utils/registration.py`

## Not available yet

- SAPIEN is not an engine Render Box runs; contact and gripper behaviour differ between PhysX and MuJoCo, so scores do not transfer one for one.
- No MJCF-to-URDF exporter with convex pieces for the loaders that prefer URDF.
- No harness image with ManiSkill to prove the class registers.
- Batched camera observations at ManiSkill's scale are not what `physics.batch` returns.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: MJCF to URDF and USD writer with convex pieces, for SAPIEN, PyBullet and Isaac loaders

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
18. Symbolic task layer: the symbolic package variant (env/graph.json), PDDL or BDDL goals over object states, a high-level ... (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
