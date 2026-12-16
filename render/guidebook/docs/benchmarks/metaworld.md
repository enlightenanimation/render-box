---
name: metaworld
title: Meta-World
description: 50 single-arm tasks for multi-task and meta reinforcement learning (2019; maintained by Farama, MIT, 1,916 stars, v3 active Dec 2026).
aliases: metaworld, multi-task / meta RL
systems: fixed-base-arm-and-gripper
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); MIT (in repo, hand-made meshes) (assets); none shipped (data)
---
# Meta-World

## What it measures

50 single-arm tasks for multi-task and meta reinforcement learning (2019; maintained by Farama, MIT, 1,916 stars, v3 active Dec 2026). Sets: MT1, MT10, MT25, MT50, ML1, ML10, ML25, ML45, and the Continual World lists. A Sawyer arm moved by a mocap body; state observations (39 numbers), 4-number actions.

- **Tasks:** 50
- **Success check:** per-task evaluate_state returns info['success'] from a distance threshold (e.g. handle_error <= 0.03)
- **Observations:** 39-D state (hand, 2 object poses, goal); optional RGB
- **Actions:** 4-D xyz delta + gripper
- **Language instructions:** no
- **Demonstrations:** none shipped; scripted policy per task in metaworld/policies

## Environment

- **Engine:** MuJoCo
- **Scenes:** 1 table, 50 task XMLs
- **Objects:** ~30 object XMLs
- **Robots:** Sawyer (mocap-driven)
- **Definition files:** one class per task in metaworld/envs/sawyer_*_v3.py (init_config, _random_reset_space, goal_space, model_name -> assets/sawyer_xyz/*.xml, evaluate_state, compute_reward); sets MT1/10/25/50, ML1/10/25/45 in env_dict.py
- **Assets come from:** hand-made

- One class per task: `metaworld/envs/sawyer_<task>_v3.py`, a subclass of `SawyerXYZEnv`. It sets `hand_low/high`, `obj_low/high`, `goal_low/high`, an `init_config` (object start, angle, hand start), `_random_reset_space`, and `model_name`, which returns one scene file `assets/sawyer_xyz/sawyer_<task>.xml`.
- `evaluate_state` returns the reward and an info dict whose `success` is a distance threshold (drawer-open: handle within 0.03 m of target). `reset_model` places the object and goal; `compute_reward` is the shaped reward.
- Parameterisation of the fifty: `metaworld/env_dict.py` maps names to classes (`ENV_CLS_MAP`), builds goal-hidden and goal-observable variants, and lists each benchmark set with train and test splits. A task variant is a sampled (object position, goal position) vector, 50 per task.
- Objects: `assets/objects/*.xml` with meshes in `assets/objects/assets/`; a scripted policy per task in `metaworld/policies/`.

Hand-made meshes and MJCF, in the repository under MIT.

## Build it in Render Box

Verdict: **today**. today for the environment files (scene, resets, success check, which Meta-World's own code can load); with small additions for closed-loop evaluation inside Render Box.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files* (the scene is one MJCF, loaded by path) and also *equivalent tasks* directly.
1. `cad.build` the object (lever, dial, drawer) with its joint; `mesh.collision`; write `sawyer_<task>.xml` including Meta-World's `xyz_base.xml` and mocap weld, or a Menagerie Sawyer for the equivalent form.
2. Write the task class: bounds, reset space, threshold. About 120 lines.
3. `physics.run` over the corners of the reset box; `physics.measure` to confirm the mechanism reaches its goal position.
4. `physics.batch` runs the 50 variants a task as rows.
5. Verifier: the same threshold on the saved final state; export with `render-box-robotics-export`, variants as hidden instances.

### Worked example: Meta-World `reach-v3` as a Render Box environment package

Written from the suite's files, not run.

#### Calls, in order (operations that exist today)

1. `world_create {files: [env/*, hidden/success.json, hidden/verify.py, ale/task.json, ale/instruction.md,
   solution/solve.sh]}`.
2. `physics.run {model: env/scene.xml, steps: 400, measures: [penetration, energy, limits, speed], frames: 4}`:
   the scene is stable and the picture shows hand, puck and goal.
3. `sandbox.run {runtime: bash, entry: sample.sh}`: a script on `/opt/tools/gfx/bin/python` reads `reset.json`,
   draws 50 rows with seed 0, applies the rejection, writes `hidden/episodes.npz`; `world_change` stores it.
4. `physics.control` session: `reset`, then a few `steps` with `ctrl` to see `obs.json`. It cannot move the mocap
   body (`# gap: physics.control sets no mocap pose`), so the weld-driven action is only exercised in `sandbox.run`.
5. `sandbox.run`: the oracle (move the mocap straight to the goal, the form of the suite's scripted reach policy)
   writes `actions.npz`; then `hidden/verify.py` on an empty submission (0) and on the oracle's (1).
6. `world_export`, `render ale export task.rwb --instance i0=...`, `render ale lint`.

#### Covers

The task's object, goal site, actuators and weld (copied values); the reset box for object and goal with the
0.15 m rejection; the 50 frozen goals; the action (delta xyz × 1/100, clipped to the mocap bounds, frame skip 5);
success at 0.05 m; horizon 500.

#### Leaves out

The Sawyer arm itself (the original welds a mocap body to the real hand of a full arm model: bring
`xyz_base.xml` and its meshes, MIT, into `env/assets/` for the real kinematics and pictures); the dense reward
(`compute_reward`); the table and wall scenery of `basic_scene.xml`; the MT/ML benchmark classes (a suite is one
package a task under `world_group_open`).

The whole package for this example (scene, robot, resets, success rule, verifier) is in the skill `render-box-benchmark-environments`, folder `examples/metaworld/`.

## Checks

Run Meta-World's scripted policy for the task (metaworld/policies) on the 50 goal variants, in their code and in ours: success rate equal within 2 of 50, and final object position within 1 cm on matched seeds.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** One `sandbox.run` script compiles the suite's published MJCF and yours with MuJoCo and prints counts (nq, nv, nu, bodies, geoms), masses, joint ranges, actuator gains and friction side by side. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** The suite publishes no demonstrations, so replay your own expert twice from the same frozen state (`physics.control` returns the state it started from) and score the two trajectories against each other with `measure.trajectory`. Pass: identical to 1e-6.
5. **The original suite loads the export.** On a machine with Meta-World installed (not a Render Box machine), point the suite at your scene file and frozen states, run its own scripted policy or a random policy for 200 episodes on both sides, and record the two success rates. Pass: within 7 points. Until that run exists, write "native load: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/Farama-Foundation/Metaworld
- Paper: arxiv.org/abs/1910.10897 ; Meta-World+ arxiv.org/abs/2505.11289
- Licence of code: MIT
- Licence of assets: MIT (in repo, hand-made meshes)
- Licence of data: none shipped
- Files read: `metaworld/envs/sawyer_drawer_open_v3.py`; `metaworld/env_dict.py`; `metaworld/assets/sawyer_xyz/sawyer_drawer.xml`

## Not available yet

- Meta-World moves the arm by a mocap body; `physics.control` sets only `qpos`, `qvel` and `ctrl` today, so the equivalent form needs position actuators on the arm or the controller layer.
- `physics.run` and `physics.batch` hold `ctrl` constant: they settle and sweep resets, they do not roll out a policy.
- Meta-World's package is not in a harness image, so the native class is checked by reading, not by import.
- Dense reward functions are hand-shaped; an agent writes them, nothing checks them against a reference.

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
29. Suite runtime images outside the engine's interpreter (robosuite, LIBERO, ManiSkill, Meta-World each in its own venv) ... (verifier, effort M)
