---
name: simplerenv
title: SimplerEnv (SIMPLER)
description: Simulated stand-ins for two real evaluation setups, built so that simulated success tracks real success for policies trained on real data (UCSD, Stanford and Google DeepMind, 2024; MIT; 1,195 stars).
aliases: real-to-sim policy evaluation, simplerenv
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (envs fork Apache-2.0) (code); own scanned and hand-made assets in ManiSkill2_real2sim, real photos as backgrounds; no separate asset licence (assets); n/a (evaluates real-data policies) (data)
---
# SimplerEnv (SIMPLER)

## What it measures

Simulated stand-ins for two real evaluation setups, built so that simulated success tracks real success for policies trained on real data (UCSD, Stanford and Google DeepMind, 2024; MIT; 1,195 stars). Eight task families: Google Robot pick coke can, move near, open/close drawer, place in closed drawer; WidowX (Bridge) put spoon on towel, carrot on plate, stack cube, eggplant in basket. RT-1, Octo, OpenVLA and pi0 report it. Engine: SAPIEN (a ManiSkill2 fork; a GPU port lives in ManiSkill 3 `digital_twins`).

- **Tasks:** 8
- **Success check:** success flags in each custom scene env (e.g. is_grasped and lifted, drawer qpos threshold, source on target) in mani_skill2_real2sim/envs/custom_scenes/*.py
- **Observations:** single RGB matching the real camera
- **Actions:** policy's native end-effector delta
- **Language instructions:** yes
- **Demonstrations:** none (replays real trajectories for sysid)

## Environment

- **Engine:** SAPIEN (ManiSkill2 fork; ManiSkill3 GPU port exists)
- **Scenes:** Google Robot kitchen counter + drawer cabinet, Bridge sink/table
- **Objects:** ~20
- **Robots:** Google Robot, WidowX 250
- **Definition files:** custom_scenes/*.py env classes + URDF robots with system-identified controller gains + green-screened real background image overlay ('visual matching') + variant aggregation configs in scripts/*.sh
- **Assets come from:** scanned set + hand-made

- Environments: `mani_skill2_real2sim/envs/custom_scenes/{grasp_single,move_near,open_drawer,place_in_closed_drawer,put_on}_in_scene.py` over `base_env.py`, in the submodule `simpler-env/ManiSkill2_real2sim`.
- Two evaluation settings. *Visual matching*: a photo of the real scene is laid behind the simulated robot and objects, and object textures are tuned to the real ones. *Variant aggregation*: many simulated variants of background, light, distractors and table texture, averaged (`scripts/*_variant_agg.sh`).
- Control matching: the robot's controller gains were fitted so simulated arm motion replays real trajectories.
- Success: per class, for example drawer joint beyond a threshold, object grasped and lifted for some steps, source object resting on target.
- `ADDING_NEW_ENVS_ROBOTS.md` is the written recipe for new ones; evaluation loop in `simpler_env/evaluation/maniskill2_evaluator.py`.

Own scans and hand-made models of the real objects and cabinet, plus real photos; no separate asset licence.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *equivalent tasks*, and this is the benchmark closest to what Render Box already does.
1. Filmed scene to metric world: `video.camera_solve`, `image.geometry`, `real2sim.reconstruct`, `real2sim.fit_pose`, `real2sim.fit_light`.
2. Objects: `image.segment` cut-outs, meshes from Blender or `cad.build`, `mesh.collision`.
3. Control matching: `physics.fit` finds actuator gains and damping that make the MuJoCo arm follow a recorded real trajectory; `measure.trajectory` reports the residual.
4. Visual matching: render robot and objects in Blender over the real plate, or composite with `ffmpeg.run`.
5. `physics.control` runs the policy on pictures; success tests as above; variants as forks.

### Worked example: SimplerEnv `PutCarrotOnPlateInScene-v0` (WidowX, Bridge setup) as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. Carry the robot: `google-deepmind/mujoco_menagerie trossen_wx250s` (BSD-3-Clause) into `env/assets/robots/trossen_wx250s/` with its meshes.
2. `world_create {files: [env/**, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
3. `physics.run {model: env/scene.xml, steps: 500, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene loads, rests, and the picture shows robot and objects.
4. `sandbox.run`: a script on `/opt/tools/gfx/bin/python` draws 24 rows from `reset.json` with seed 0
   (columns named after each variable, `<name>_quat` for a yaw), applies the rejections, settles, and writes
   `hidden/episodes.npz`; `world_change` stores it.
5. `physics.control` session: `reset`, a few `steps` with `ctrl`, read `obs.json` against `observe.json`.
6. `sandbox.run`: the oracle (waypoints in joint space from `mink` inverse kinematics, in the image) writes
   `actions.npz`; `hidden/verify.py` must give 0 on an empty submission and 1 on the oracle's.
7. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Controller

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: arm `pd_ee_target_delta_pose_align2` and gripper `pd_joint_pos` (7-D end-effector delta) at 5 Hz, sim 500 Hz.

#### Covers

the success rule `src_on_target` (plan position within the plate, at most 0.02 m above it, resting on it and released); 24 frozen layouts; 60 steps at 5 Hz; the instruction string.

#### Leaves out

what the benchmark is for: the real-photo background, the tuned robot colours and controller gains that make simulated success track real success (needs `real2sim` assets and a matched camera); the Google Robot tasks; the partial-credit flags (`moved_correct_obj`, `consecutive_grasp`).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/simplerenv/`.

## Checks

SIMPLER's own two measures against real results for the same policies (RT-1 checkpoints, Octo): Pearson correlation above 0.8 and mean maximum rank violation under 0.1 across at least four policies and three task families.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite.** SimplerEnv (SIMPLER) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/simpler-env/SimplerEnv
- Paper: arxiv.org/abs/2405.05941
- Licence of code: MIT (envs fork Apache-2.0)
- Licence of assets: own scanned and hand-made assets in ManiSkill2_real2sim, real photos as backgrounds; no separate asset licence
- Licence of data: n/a (evaluates real-data policies)
- Files read: `ADDING_NEW_ENVS_ROBOTS.md`; `ManiSkill2_real2sim:mani_skill2_real2sim/envs/custom_scenes/open_drawer_in_scene.py`

## Not available yet

- Google Robot and WidowX models with fitted gains in a robot library (Menagerie has both arms).
- A per-step picture path fast enough for image policies at 3 to 5 Hz over hundreds of episodes.
- Evidence of sim-to-real correlation for our MuJoCo copies; SIMPLER's claim rests on that measurement.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: equivalent tasks on MuJoCo: environment runtime, controller layer, re-made assets

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
12. Open object and scene sets with licences and physical properties (YCB, Google Scanned Objects, checked Objaverse ... (asset set, effort M)
14. Equivalent task packs for Isaac-based suites (licence-gated engine): each task list rebuilt as packages on MuJoCo and ... (exporter, effort L)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
21. ManiSkill exporter: generated BaseEnv (_load_scene, _initialize_episode, evaluate) with register_env from the package (exporter, effort M)
