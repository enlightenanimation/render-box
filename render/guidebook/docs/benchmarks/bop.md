---
name: bop
title: BOP Challenge (6D pose)
description: The 6D object pose benchmark (since 2018, yearly): detection and pose of known and unseen objects across a dozen datasets (LM-O, T-LESS, YCB-V, HOT3D, industrial sets).
aliases: bop, perception benchmark with synthetic training renders
systems: rigid-bodies-and-contact
tasks: benchmark-task-with-verifier, scene-and-task-environment, policy-or-controller-evaluation, teleoperation-and-demonstration-data
licence: MIT (code); dataset-specific (LM, YCB-V, T-LESS, HOT3D...) (assets); per dataset (data)
---
# BOP Challenge (6D pose)

## What it measures

The 6D object pose benchmark (since 2018, yearly): detection and pose of known and unseen objects across a dozen datasets (LM-O, T-LESS, YCB-V, HOT3D, industrial sets). Its synthetic training images are rendered physically with BlenderProc.

- **Success check:** VSD/MSSD/MSPD average recall, bop_toolkit_lib/pose_error.py
- **Observations:** RGB and/or state
- **Actions:** joint or ee
- **Language instructions:** no
- **Demonstrations:** see repo

## Environment

- **Engine:** BlenderProc for synthetic data; real test images
- **Definition files:** BOP dataset format: models/*.ply, scene_camera.json, scene_gt.json
- **Assets come from:** scanned set

The BOP dataset format read by `bop_toolkit_lib/dataset_params.py` and `inout.py`: `models/obj_*.ply` with `models_info.json`, and per scene `scene_camera.json`, `scene_gt.json`, `scene_gt_info.json`, `rgb/`, `depth/`, `mask/`. Errors (VSD, MSSD, MSPD) are in `bop_toolkit_lib/pose_error.py`, evaluation in `scripts/eval_bop19_pose.py`.

Toolkit MIT; each dataset has its own licence (several CC-BY, some non-commercial).

## Build it in Render Box

Verdict: **today**. today.

Read the skill `render-box-benchmark-environments` first: it gives the package, the steps and the proof. The steps below use only operations that exist; they were written from the suite's files and have not been run.

(native files). Render Box can make this today in substance: drop objects with `physics.run`, render RGB, depth and object-id passes in Blender, and write the JSON files in `sandbox.run`. The toolkit's own loader then reads it.

## Checks

Train a public detector on a generated set and report average recall on a public test set against the BlenderProc-trained figure.

Read through `gh api` on 13 Dec 2026; nothing was run.

### Prove it, step by step

Each step ends in a number written to `hidden/reference/equivalence.json`. Steps 1 to 4 and 6 use operations that exist; step 5 runs outside Render Box, whose image carries no second simulator.

1. **Model parity.** The original is not MJCF: one `sandbox.run` script reads its robot and object descriptions (URDF through yourdfpy, where published) and compiles yours with MuJoCo; compare link masses, joint ranges and limits. Pass: within 1 %, differences listed.
2. **Resets.** `sandbox.run` draws 1,000 resets from `env/reset.json` and reports the share rejected and each variable's range against the suite's; `physics.batch` then steps the frozen rows of `hidden/episodes.npz` with `measures` penetration and energy. Pass: no row diverges, no reset is already solved.
3. **The scripted expert.** Write `solution/policy.py` (reach, grasp and move by joint targets from inverse kinematics, or the task's own closed-form solution). Run it over every frozen episode inside one `sandbox.run` with the verifier's loop; watch one episode through a `physics.control` session with `frames` true. Pass: the expert succeeds on at least 90 % of episodes and a zero policy on none.
4. **Replay.** Where the suite publishes demonstrations with states and actions (see repo), convert a few to plain arrays outside, start from each first state, apply the actions in `sandbox.run`, save the trajectory and score it with `measure.trajectory` against the recorded one. Pass: rms under 1 cm over the first second, the same final success.
5. **The original suite.** BOP Challenge (6D pose) cannot load MJCF, so there is no native load. On a machine with it installed (not a Render Box machine), run the same expert or a published checkpoint for 200 episodes a task on its side and compare with step 3's rate. Pass: within 7 points. Until that run exists, write "reference run: not run".
6. **The task folder.** `world_export`, `render ale export`, `render ale lint`: the empty submission scores 0 and the oracle 1.

## Sources

- Code: https://github.com/thodan/bop_toolkit
- Paper: arxiv:1808.08319
- Licence of code: MIT
- Licence of assets: dataset-specific (LM, YCB-V, T-LESS, HOT3D...)
- Licence of data: per dataset
- Files read: `README`; `LICENSE`

## Not available yet

- No BOP-format writer (scene_camera, scene_gt, masks) as a checked recipe (format exporter, effort S; bop_toolkit (MIT), BlenderProc (GPL-3.0) as reference).

Builds that would close it (numbers are the build list's ranks in `catalogue.json`):

1. render.robot_env.v1 package and its schema check (env/ + hidden/ files with its rulings; the package check is the first ... (verifier, effort S)
11. Scene builders: table, counter and kitchen layouts, multi-room houses from a floor plan, and terrain grids as height ... (operation, effort M)
19. Segmentation frames and a named observation spec in physics.control and physics.run frames; faster frames for image ... (operation, effort M)
