---
name: robomimic
title: robomimic
description: The imitation-learning study and dataset suite on robosuite (ARISE, 2021, MIT, 1,626 stars).
aliases: offline imitation datasets
systems: fixed-base-arm-and-gripper, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); robosuite's (assets); datasets released freely (stated MIT/CC in docs; check per file) (data)
---
# robomimic

## What it measures

The imitation-learning study and dataset suite on robosuite (ARISE, 2021, MIT, 1,626 stars). Five tasks: Lift, Can, Square, Transport, ToolHang, with proficient-human (200 demos), multi-human (300) and machine-generated sets. Diffusion Policy and most imitation papers report it.

- **Tasks:** 5
- **Success check:** robosuite _check_success; rollouts in robomimic/utils/train_utils.py
- **Observations:** low-dim or 2 x 84px images
- **Actions:** OSC pose
- **Language instructions:** no
- **Demonstrations:** PH 200/task, MH 300/task, MG; HDF5 with states and model XML per episode

## Environment

- **Engine:** MuJoCo (robosuite)
- **Scenes:** robosuite arenas
- **Objects:** robosuite objects
- **Robots:** Panda
- **Definition files:** no envs of its own: Lift, Can, Square, Transport, ToolHang from robosuite, addressed through env_meta JSON stored in each HDF5
- **Assets come from:** hand-made

robomimic has no environments of its own. Each HDF5 dataset carries `env_args` (environment name, robosuite version, controller config) in its attributes, and each episode stores `states` (flattened MuJoCo state), `actions`, observations and the episode's `model_file` (the whole MJCF as a string). `robomimic/utils/env_utils.py` rebuilds the environment from that metadata; rollouts in `utils/train_utils.py` count `env.is_success()`, which is robosuite's `_check_success`.

robosuite's hand-made assets (MIT). Datasets are free to download.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files* at the dataset level. A Render Box world already saves a model and a state trace (`rows.npz` from `physics.run`), which is the same content as a robomimic episode.
1. Build the task as for robosuite.
2. Roll out a scripted or learned controller with `physics.control`; keep states and actions.
3. Convert in `sandbox.run`: write HDF5 groups `data/demo_N/{states,actions,obs}` with the MJCF string and `env_args`.
4. Verifier: success rate over hidden start states, computed from final states.

### Worked example: robomimic `Square` (robosuite `NutAssemblySquare`) as a Render Box environment package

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

Today: `{"type": "joint_position", "normalized": true}` on the carried model's actuators. Original: OSC_POSE (7-D) at 20 Hz; robomimic evaluates with horizon 400.

#### Covers

table height 0.82; the nut's start box (x -0.115 to -0.11, y 0.11 to 0.225, any yaw, z offset 0.02); success when the nut is within 0.03 m of peg1 in x and in y and below table + 0.05 m; horizon 400.

#### Leaves out

the 200 proficient-human demonstrations and the HDF5 they come in (`env/demos/demos.hdf5`: `data/demo_i/{states, actions, obs/*}`, `model_file` attribute, `mask/{train,valid}`; written by the builds listed below); the wrist camera (it lives in the carried robot model); OSC actions; the round nut.

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/robomimic/`.

## Checks

Round trip: write our traces to HDF5, load with robomimic's dataset class, play back with its playback script (described, not run); states must reset exactly (max qpos difference under 1e-6).

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (PH 200/task, MH 300/task, MG; HDF5 with states and model XML per episode), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite loads the export.** On a machine with robomimic installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/ARISE-Initiative/robomimic
- Paper: arxiv.org/abs/2108.03298
- Licence of code: MIT
- Licence of assets: robosuite's
- Licence of data: datasets released freely (stated MIT/CC in docs; check per file)
- Files read: `robomimic/utils/train_utils.py`; `robomimic/exps/templates/bc.json`

## Not available yet

- A trace-to-robomimic-HDF5 (and LeRobot) writer.
- A demonstration source: scripted expert or motion planner.
- robosuite in a harness image so `env_args` reconstructs.

- Closed-loop rollouts at volume: `physics.control` is one call a step and one world a session; `physics.batch` holds `ctrl` constant.

What it needs, in one line: Trace to dataset writers: robomimic HDF5, LeRobot, RLDS, Minari from rows.npz and actions

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
8. robosuite-family exporter: generated ManipulationEnv subclass over scene.xml, composite-controller config, robomimic ... (exporter, effort M)
10. Demonstration and episode writers: robomimic HDF5, LeRobot dataset, RLDS, Habitat-style episode JSON (h5py and pyarrow ... (exporter, effort S)
