---
name: surrol
title: SurRoL
description: Fourteen surgical-robot tasks (IROS 2021, CUHK) on the da Vinci Research Kit in PyBullet: needle reach, pick and regrasp, gauze retrieve, peg transfer, bimanual needle handover, and endoscope tracking tasks.
aliases: surgical
systems: rigid-bodies-and-contact, bimanual-and-mobile-manipulator
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); dVRK URDF + hand-made needles, blocks (MIT repo) (assets); scripted demos (data)
---
# SurRoL

## What it measures

Fourteen surgical-robot tasks (IROS 2021, CUHK) on the da Vinci Research Kit in PyBullet: needle reach, pick and regrasp, gauze retrieve, peg transfer, bimanual needle handover, and endoscope tracking tasks. The usual benchmark for surgical RL.

- **Tasks:** 14
- **Success check:** goal-distance threshold (Gym GoalEnv _is_success) surrol/tasks/*.py
- **Observations:** state or RGB-D
- **Actions:** cartesian delta + jaw
- **Language instructions:** no
- **Demonstrations:** scripted oracle per task

## Environment

- **Engine:** PyBullet
- **Robots:** dVRK PSM, ECM, bimanual PSM
- **Definition files:** surrol/tasks/{needle_pick,gauze_retrieve,peg_transfer,...}.py + surrol/assets
- **Assets come from:** hand-made

Task classes in `Benchmark/state_based/surrol/tasks/` (`needle_pick.py`, `peg_transfer.py`, `ecm_reach.py`) over `psm_env.py` and `ecm_env.py`, following the Gym goal interface: `_sample_goal`, `_env_setup` (object poses in the workspace), `_is_success` (object within a distance threshold of the goal) and a scripted oracle. Assets are URDFs under `surrol/assets/`.

dVRK arm models and hand-made needle, gauze, peg-board meshes in the repository; code MIT.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(equivalent tasks). Write the MJCF scene in a `sandbox.run` script (robot from the carried robosuite assets or an open Menagerie model), make each object with `cad.build` or Blender and its hulls with `mesh.collision`, prove it settles with `physics.run` and `physics.measure`, drive it with `physics.control`, put the success predicate in `hidden/verify.py`, fork the world for each reset (`world_branch`), then `world_export` and `render ale export`. The dVRK patient-side arm needs an MJCF with its remote-centre-of-motion linkage; needles and peg boards are `cad.build` parts.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/surrol/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Run each task's scripted oracle on 100 sampled goals; success within 5 points of the PyBullet figure.

Read through `gh api` on 13 Dec 2026; nothing was run.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (the suite ships a scripted or planned solution to follow). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (scripted oracle per task), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** SurRoL cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/med-air/SurRoL
- Paper: arxiv:2108.13035
- Licence of code: MIT
- Licence of assets: dVRK URDF + hand-made needles, blocks (MIT repo)
- Licence of data: scripted demos
- Files read: `README`; `LICENSE`

## Not available yet

- No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class (exporter, effort M; Gymnasium 1.4 (already in the image)).
- No controller layer: operational-space, impedance or mocap end-effector control (engine, effort S; mink (in the image), robosuite controllers).
- No open dVRK patient-side manipulator model in MJCF (asset source, effort S; dVRK URDF (open) converted with MuJoCo's compiler).

What it needs, in one line: No environment runtime: reset sampler, step loop and success predicate as a Gymnasium class; No controller layer: operational-space, impedance or mocap end-effector control

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
5. Predicate and reward vocabulary render.predicate.v1: geometric atoms (distance, height, joint range, on, in, contact, ... (verifier, effort S)
6. Reset sampler render.reset.v1: fixed values, regions on a surface, yaw, rejection between variables, settle, variation ... (operation, effort S)
15. MJCF to URDF converter (per robot and object, visual and collision meshes kept apart) with a round-trip check (exporter, effort M)
20. PyBullet task-class exporters over the URDF set (Ravens and VIMA-Bench form first, then CALVIN) (exporter, effort M)
