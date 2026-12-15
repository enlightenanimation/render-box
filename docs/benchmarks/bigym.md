---
name: bigym
title: BiGym
description: 40 bimanual mobile tasks for a Unitree H1 humanoid in kitchens, with VR demonstrations (Dyson Robot Learning Lab, 2024; Apache-2.0; the repository now lives at NeuracoreAI/bigym, 231 stars; a successor swirl-uk/BiGym2).
aliases: bimanual humanoid mobile manipulation
systems: fixed-base-arm-and-gripper, bimanual-and-mobile-manipulator, humanoid
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: Apache-2.0 (code); in repo, Apache-2.0 (hand-made kitchen props) (assets); demos downloadable, Apache (data)
---
# BiGym

## What it measures

40 bimanual mobile tasks for a Unitree H1 humanoid in kitchens, with VR demonstrations (Dyson Robot Learning Lab, 2024; Apache-2.0; the repository now lives at `NeuracoreAI/bigym`, 231 stars; a successor `swirl-uk/BiGym2`). MuJoCo.

- **Tasks:** 40
- **Success check:** _success() per env class from joint states and prop poses
- **Observations:** 3 RGB + proprio
- **Actions:** joint position or floating-base delta
- **Language instructions:** no
- **Demonstrations:** VR teleop demos per task

## Environment

- **Engine:** MuJoCo
- **Scenes:** kitchen presets (14 YAML)
- **Objects:** dishwasher, cupboards, plates, cutlery, groceries
- **Robots:** Unitree H1 with grippers
- **Definition files:** env class per file bigym/envs/*.py + preset YAML (bigym/envs/presets/*.yaml placing prop MJCFs from bigym/envs/xmls) + props classes in bigym/envs/props
- **Assets come from:** hand-made

A class per task family in `bigym/envs/*.py` (`dishwasher.py`, `cupboards.py`, `move_plates.py`, `groceries.py`, `pick_and_place.py`); a preset YAML per scene in `bigym/envs/presets/*.yaml` that places prop MJCFs from `bigym/envs/xmls/`; prop classes in `bigym/envs/props/`. Success is a method on the class reading joint states and prop poses.

## Build it in Render Box

Verdict: **with small additions**. with small additions.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

Form: *native files*: presets are YAML over MJCF props.
1. Prop with `cad.build` (a dishwasher with door and racks), `mesh.collision`, MJCF.
2. A preset YAML and a prop class; a task class with reset and success.
3. `physics.run`, `physics.measure`. Menagerie has the H1.

The whole package for this benchmark (scene, robot, resets, success rule, frozen episodes) is in the skill `render-box-benchmark-environments`, folder `examples/bigym/`: one task, made from a template, loaded and stepped; its README says what it leaves out.

## Checks

Replay 20 VR demonstrations a task from stored states for five tasks: success verdict equal on all.

## Sources

- Code: https://github.com/NeuracoreAI/bigym
- Paper: arxiv.org/abs/2407.07788
- Licence of code: Apache-2.0
- Licence of assets: in repo, Apache-2.0 (hand-made kitchen props)
- Licence of data: demos downloadable, Apache
- Files read: `bigym/envs/dishwasher.py`; `bigym/envs/presets/counter_dishwasher.yaml`

## Not available yet

- BiGym in a harness image.
- Whole-body or floating-base control for the humanoid's action modes.

What it needs, in one line: environment runtime (reset, step, predicate) and their format exporter

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
2. rbenv: one Gymnasium runtime that loads a package (reset sampler, controller substeps, predicate, reward terms, ... (exporter, effort M)
4. Controller layer in rbenv and physics.control: joint position and velocity with PD gains, OSC pose, IK pose (mink), ... (operation, effort M)
7. Checked robot set as MJCF with licences (Panda, UR5e, Sawyer, xArm, WidowX, Google Robot, ALOHA, Fetch, Stretch, Spot, ... (asset set, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
13. Articulated-object maker: a part tree with hinge and slide joints, ranges, damping, handles and open/closed thresholds ... (operation, effort M)
30. CAD and assembly task packages: cad.build parts with mating constraints and an assembly-success predicate (operation, effort M)
