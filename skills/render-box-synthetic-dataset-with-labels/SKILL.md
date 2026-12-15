---
name: render-box-synthetic-dataset-with-labels
description: Make training or test data whose labels come from the scene itself: images with boxes, masks, depth, normals, object poses, keypoints or flow, or simulation outputs paired with their inputs, as a dataset folder in a standard format with a recipe that regenerates it. Use it for "5,000 labelled images of these parts in a bin". Not for robot episodes with actions, one beauty render or labels from a detector.
---

# Synthetic dataset with labels

Use it when a person wants training or test data whose labels come **from the scene itself**: images
with boxes, instance and class masks, depth, normals, 6D object poses, keypoints, optical flow; or
simulation outputs paired with their inputs (load case to stress field, conformer to energy). The
product is a dataset folder in a standard format with a recipe that regenerates it.

Not for: robot episodes with actions (`render-box-teleoperation-and-demonstration-data`), one beauty render, or labels made
by running a detector over pictures (those are guesses, not ground truth).

## What done looks like

1. A recipe file: assets, classes, randomisation ranges with units, sensors, image size, counts, seed.
   Same recipe and seed, same dataset.
2. The dataset **loads in the format's reference reader** (pycocotools for COCO, bop_toolkit for BOP).
3. Label checks pass on every image: each box inside the image and enclosing its mask; mask area
   equals its run-length area; projected 3D pose overlaps its mask (IoU above 0.95); depth finite.
4. A class-balance and occlusion table (instances per class; share of instances more than 50% hidden).
5. Stated variation: camera distance and elevation ranges, light count and intensity range, how many
   materials and backgrounds.

## Define the target first

Name the model the data is for and the real conditions it must meet (camera, distance, lighting).
Plan 1,000 to 10,000 images for a detector fine-tune; a few hundred for a first test. Plan a **real
validation set** from the start: practitioners report that purely synthetic training stalls, and mix
rendered objects over real background photographs. Cycles on the G4: seconds a frame at 640 x 480 with
low samples and denoising, so 1,000 frames is tens of minutes: several calls, by `items`.

Keep the model, the task file, every script and the measured results as source in one project world (`render-box-worlds`), one version per change, so a result names the version that made it. Read `render-box-game-engines-physics` for the solvers.

## Steps

1. Assets with real scale: `cad.build`, `mesh.collision`, or library models; one class id per object.
2. Plausible resting poses: `physics.batch` drop-and-settle with `count` scenes, then
   `export_row` or the `rows.npz` final poses; `measures: ["penetration"]` must be clean.
3. Today: a Blender Python script under `blender.render` can render RGB and write object-index and
   depth passes; assembling COCO or BOP files is a hand-written `sandbox.run` step. No writer exists. In `sandbox.run`, imagecorruptions 1.1.2 adds camera damage (noise, blur, weather, digital artefacts at severity 1 to 5) to rendered frames for a robustness split.
4. To add: a labelled-dataset rendering operation (not built), which
   samples, renders with the passes on, writes annotations and runs the load check.
5. Review: `image.sheet` contact sheet with labels drawn; the balance table; ten worst-occluded
   samples looked at.

## Loop

**Look brief.** Fill `src/look.md` before any code, as a target sheet in place of a look: goal · target (every sample loads; boxes enclose their masks within 2 px; class balance within 10 percent of the plan) · fixed (SI units, Z up, the given model, masses and sizes) · checks (measured first, then seen) · judge at (frames 1, 8 and 16) · trial limit (3 branches a rung, 12 runs).
**Lookups.** `docs_list` then `docs_get` for: this skill; the sheet of the physical system under `docs/systems/`; `docs/styles/<style>.md` when a film, page or picture is part of the result; `render-box-game-engines-physics` and the skill of each operation named under Trigger and Judge. Again at each rung marked (lookup). **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with synthetic dataset with labels"}`; `docs_list {q: "what number passes for synthetic dataset with labels"}`; `docs_list {q: "what should I do first on synthetic dataset with labels"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/render_scene.py` · `src/classes.json` · `src/write_labels.py` · `assets/<object models>`. Never in the world: traces, rows, plots, pictures, video, reports, checkpoints, caches.
**Trigger.** `blender.render {script: "src/render_scene.py", frame_start: 1, frame_end: 16, samples: 16}` as saved in the recipe; writes 16 images with object-index and depth passes; a few minutes.
**Judge.** Frames 1, 8 and 16 on one `image.sheet` with labels drawn: each box encloses its mask within 2 px. The settled poses read by `physics.measure`: penetration under 2 mm. The loader test reads 16 of 16 samples. Compare with the parent version at the same frames: `measure.visual` between the two renders shows what changed. A fail names its cause and the direction of the next change.
**Ladder.** 1 one scene, one object, a box label — check: the box encloses the object's mask within 2 px · 2 settled clutter — check: penetration under 2 mm in every scene · 3 masks, depth and poses — check: pose reprojection under 2 px · 4 randomised light, texture and camera (lookup) — check: class balance within 10 percent of the plan · 5 the full set and its loader test (lookup) — check: 100 percent of samples load; the 10 most occluded are looked at. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: labels come from the scene itself. Not for a generator, whose pictures carry no true labels.

## Systems

| System | Fit | Missing today | Verified by |
| --- | --- | --- | --- |
| Fixed-base arm and gripper | core | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | pycocotools loads it; re-projected poses overlap masks IoU > 0.95 |
| Road vehicle and driving | core | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | 3D boxes project inside 2D boxes; class counts match the recipe |
| Rigid bodies and contact | core | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | no interpenetration in the settled state (`physics.measure` penetration) |
| Articulated objects and furniture | core | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | labelled axis equals the model's joint axis |
| Crowds, traffic and agents | core | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | track ids persist; boxes match projected agents |
| Dexterous hand | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | keypoints re-project inside their masks |
| Bimanual and mobile manipulator | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | masks cover both arms' links by id |
| Wheeled and tracked robot | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | depth reprojects between consecutive poses within 2 px |
| Custom mechanism and hardware design | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | class map matches the CAD part list |
| Humanoid | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | keypoints match site positions |
| Quadruped and legged robot | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | height map matches geometry within 1 cm |
| Drone and aerial vehicle | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation; and no simulator operation for this system (`physics.batch` / `physics.run` (thrust as site actuators; no rotor aerodynamics)) | boxes enclose masks |
| Cloth, rope and thin shells | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | keypoints lie on the mesh's labelled vertices |
| Soft bodies and elastic solids | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | labels equal simulated node positions |
| Liquids | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | volume label equals particle count x particle volume |
| Smoke, gas and aerodynamics | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation; and no simulator operation for this system (none today (no CFD operation)) | mask equals density above threshold |
| Granular material and powders | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | volume label equals particle volume |
| Fracture and destruction | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation; and no simulator operation for this system (none today) | mask from the fracture surface ids |
| Structures under load | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation; and no simulator operation for this system (`sandbox.run` (own solver); no FEM operation today) | each sample's reactions balance its loads within 0.1% |
| Molecules and particles | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | energy and forces from `chem.measure` on a re-run agree |
| Human body and biomechanics | works | no label passes beyond RGB and depth, no COCO, BOP or YOLO writer, no recipe operation | keypoints equal model sites |

Rare: Boat and underwater vehicle, Soft and continuum robot, Heat and diffusion, Waves, optics and fields, Orbits and many-body gravity.

## Add complexity in this order

One object, fixed light, labels proven → pose range → camera range → lights and materials → clutter
and distractors with occlusion labels → real backgrounds → sensor effects (noise, blur, exposure) →
video with flow and tracks.

## Sub-kinds

Detection and segmentation (COCO, YOLO) · 6D pose (BOP) · depth and normals · keypoints and part
segmentation of articulated objects (joint axes as labels) · tracking of crowds and traffic
(`crowd.run` `tracks.json` gives ids and paths) · defect and damage imagery · simulation-pair datasets
for surrogate models (structures, heat, molecules: `chem.batch` energies and forces).

## How it is verified

The reference reader loads it; geometric label checks; regeneration from the recipe gives the same
hashes; and, when the person has real images, a detector trained on the set is scored on them. The
last is the only test of usefulness and is the person's to run.

## Benchmarks that exercise this

BOP Challenge (pose error metrics; its PBR training images are BlenderProc output) · Infinigen
(Indoors and Articulated) · PartNet-Mobility (part and joint labels) · Physion · ProcTHOR · ManiSkill 3
(labelled frames at tens of thousands a second) · CARLA, MetaDrive and ScenarioNet (driving labels) ·
BlenderGym and SceneEval (scene correctness).

## Toolkits

Only the operations named in the steps exist. The packages below marked to add, first or later are open-source candidates; none is in the worker image unless a step above uses it.

First: BlenderProc (GPL-3.0, runs inside Blender as a separate program: allowed) for sampling, passes
and COCO, BOP, HDF5 writers; pycocotools and bop_toolkit (permissive) as verifiers. Later: Kubric
(Apache-2.0) for flow and tracks; Scenic (BSD-3) for constraint-based scene recipes; Infinigen (BSD-3)
for varied assets; Madrona's batch renderer for policy pixels. Refused: Isaac Sim Replicator
(company-licensed); BlenderProc and Kubric do the same job.
- `labels.points` labels any simulator's positions: keypoints, oriented 3D box corners with 2D boxes, MOT track ids and height maps (from a points.npz, or a MuJoCo model's sites and bodies).
- `dataset.render` draws the pictures for those labels: recorded MuJoCo states through its renderer, any simulator's points as discs from the same camera (with an instance and depth mask that lines up with `labels.points`), and heat or wave fields on one fixed colour scale.

## Not available yet

`dataset.labels` is the labelled-dataset operation for MuJoCo models: a seeded recipe (`scatter`, `count`, `seed`,
`settle_steps`) or a `physics.run` trace gives the states; ray casting gives exact masks, boxes, depth, visible share,
poses and joint axes; one zip holds COCO, YOLO and a BOP scene. Where a step names a labelled-dataset rendering
operation, use it for MuJoCo scenes. Not built: keypoints, 3D box corners, track ids, labels for Blender-only fields.

Nothing in this skill has been run on Render Box; its numbers are starting values from published work.

Common failures and their fixes are in `lessons.md`.
