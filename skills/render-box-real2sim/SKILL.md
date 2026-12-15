---
name: render-box-real2sim
description: Turn a filmed room into a metric Blender world and keep the model honest against the film on Render Box (real2sim.reconstruct, measure.xray, real2sim.fit_pose, real2sim.fit_light, blender.render passes). Load it before rebuilding a real space, matching a product or prop to its footage, or relighting a model to a plate.
---

# Real2Sim on Render Box

Read `render-box` first for the call flow and `render-box-worlds` for worlds, versions and merges. This loop builds a
reference world from a plate, edits a Blender scene against it, and measures the scene against the film until the
gaps are inside tolerance. Every step is an op with a scored `out/metrics.json`; a failed blocker refuses by name.

For inspection alone, reuse the existing world and matching comparison passes. Stop after reporting the object
queue and suggested frames. A second pass with altered tolerances answers a different question. Propose it
separately only if a specific discrepancy needs investigation.

## The loop

1. **Solve the plate.** `video.camera_solve` on the frames (at least 30 with parallax). It gives `out/cameras.json`,
   `out/points.ply` and the lens. A solve that refuses `CAMERA_SOLVE_UNRELIABLE` stops the loop: film again or pick
   a steadier stretch.
2. **Measure depth and masks.** `image.geometry` (metric depth, GPU) on 3 to 8 solved frames spread along the
   plate, each with `fov_x_deg` from the solve's lens: `2 * atan(width / 2 / fx)` in degrees. `image.segment` or
   `video.segment` for each object you will model, one mask per chosen picture.
3. **World v0.** `real2sim.reconstruct` with `cameras`, `points`, `frames`, `geometry`, `indices` (each picture's
   frame index in the solve, same order), `objects` (a .json of names and masks) and, when a printed AprilTag 36h11
   is in the room, `tag_size_m` (its black square's outer side; `tag_id` when more than one shows). It scales the solve
   into metres (by the tag when given) and writes `out/world/`: `world.json`, metric cameras, aligned depth, masks and
   reference point clouds. Save it with `world_create`; this is version 0.
4. **Edit in Blender.** Build or place the scene's objects in a Blender session from `reference/points.ply` and
   `reference/objects/<name>.ply`; keep the solve's cameras.
5. **Render with passes.** `blender.render` with `passes: true` from the world's cameras (at most 15 frames an item):
   `out/passes.json`, depth EXRs and object-id PNGs beside the pictures. Object names in the scene must match the
   names in `world.json`.
6. **X-ray.** `measure.xray` with `world` (send the world's `frames/`, `depth/` and `masks/` under `world/`) and
   `passes` with its files. It writes `out/xray/NNNN.png`, `out/queue.json` (objects worst first, each with the
   frames that show it best) and a score. `XRAY_UNPAIRED` means the render's cameras or lens are not the world's:
   render again from `world/cameras.json`.
7. **Fix the first object in the queue.**
   - Placement: `real2sim.fit_pose` with the object's mesh in world coordinates and its reference cloud. `floor` for
     things resting on the floor, `rigid` otherwise, `rigid_scale` only when the size itself is unknown. Multiply
     `transform` onto the object's `matrix_world`.
   - Light: render each light alone (OPEN_EXR, the reference camera and size), then `real2sim.fit_light` with those
     renders as `basis`, the filmed frame as `reference` and a mask that leaves out windows and anything unmodelled.
     Multiply each light's energy by its gain.
8. **Accept or reject.** Render and X-ray again. Accept the edit as a new world version only when the object's
   median residual fell and its IoU rose; otherwise branch it off and keep the earlier version. Repeat from step 5
   until `depth_m` passes and no object warns on IoU.

## Reading the numbers

| Number | Where | Meaning | Act |
| --- | --- | --- | --- |
| `scale_spread` | reconstruct | farthest picture's scale from the median, over the median | above 0.15 refuses; check the solve's focal first |
| `depth_error` | reconstruct | aligned depth's median relative error at the solve's points | above 0.1 refuses: depth and solve disagree in shape |
| `median_abs_m` | xray queue | how far the model's surface sits from the film | the object's placement error, in metres |
| `iou` | xray queue | rendered silhouette against the filmed mask | under 0.8 warns: wrong outline or size |
| `fitness`, `rms_m` | fit_pose | share of reference points on the model, and their spread | under 0.6 refuses |
| `ambiguous` | fit_pose | another turn fits almost as well | a symmetric object: decide its front by eye |
| `rel_rmse` | fit_light | the lit model's error over the film's brightness | above 0.1 refuses: a light is missing or a mask is wrong |
| `conditioned` | fit_light | two lights this view cannot tell apart | merge them, or fit from a second view |

## What the scale is worth

`image.geometry`'s metres are a learned guess. With the model it used until 14 Dec 2026, on two TUM office plates with
motion-capture cameras (10 Dec 2026) the world's scale was 14 and 10 per cent off with three pictures, and 11 per cent with eight. Put a printed AprilTag 36h11 in the
room, measure its side and pass `tag_size_m`: its corners, triangulated from the solve's cameras in every picture
that shows it, set the scale (a 0.5 m tag about 25 to 30 px wide in three 160x120 pictures came within 0.6 per cent on a local
run, 10 Dec 2026, and 1.8 per cent on the hosted engine with the depth 15 per cent high, 12 Dec 2026; a tag
larger in the picture does better), and `depth_scale` in `world.json` keeps the depths' own reading for comparison. The larger the tag in the
picture, the better. Without a tag, measure one thing you know in the reference cloud (a door 2.0 m, a table 0.75 m)
and correct the scale by that ratio. A solve with the wrong focal shows as pictures disagreeing on the scale: one TUM plate solved at
47.6 degrees for its true 61.7 gave a spread of 0.27 and refused.

## Conventions

- Cameras are OpenCV: `w2c` maps world to camera, x right, y down, z forward, metres. Blender's `matrix_world` is the
  camera-to-world with z backward; the ops convert.
- The principal point: `blender.render` passes use the pixel-centre convention (`cx = W/2 - 0.5`), the solve
  `cx = W/2`; X-ray compares them with that half pixel allowed.
- Depth: `reference/` and `depth/NNNN.npz` hold metres, 0 where none; the pass EXRs hold z along the view, and at or
  above `depth_none_at_or_above` means nothing was hit.
- Object ids in passes count from 1 in name order; 0 is background.

## Do not

- Do not model from a single picture's depth: its scale and shape are both a guess, so use at least three.
- Do not fit a pose to an object the queue shows occluded in every frame; film it from where it is visible.
- Do not let an X-ray picture or its edges into a delivered frame: they are evidence under `qc/`, never film.
- Do not use Pi3, VGGT or SAM 3 (licences); there is no second depth or segmentation model.

## Choosing and checking image components

Use `open3d` to compare registered point clouds and inspect distance outliers. Use `scipy` for a numerical fit and `scikit-learn` for outlier-resistant estimation. Reserve unseen points to check the transform. A fit that looks good on its inputs and fails elsewhere often needs a wider baseline or a corrected coordinate convention.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, `src/scene.py` and the film · check: the target is written first, for example the model overlays the film with the reprojection under the page's bound; `world_files` lists every path the recipe names · search: "real to sim", "real2sim"
2. **Solve the camera** · ops `video.camera_solve` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the camera solve reads in the page's bound · search: "camera solve", "film"
3. **Reconstruct** · ops `real2sim.reconstruct` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: metric geometry · search: "reconstruct", "metric"
4. **Fit pose and light** · ops `real2sim.fit_pose`, `real2sim.fit_light` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: objects and light fit the film · search: "fit pose", "fit light"
5. **Lay out the parts on trunk** · ops `blender.render` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `real2sim.fit_pose`, `real2sim.fit_light` · world `world_branch {world_id, name}` per part: `room`, `objects`, `light` · check: `room` writes `src/parts/room.py` (room geometry); `objects` writes `src/parts/objects.py` (fitted objects); `light` writes `src/parts/light.py` (fitted light); each passes its own check alone · search: "filmed room", "reconstruction"
7. **Assemble by merge** · ops `blender.render` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge room"
8. **Branch and compare** · ops `real2sim.fit_pose`, `real2sim.fit_light` · world `world_branch {world_id, name}` per alternative (two reconstructions), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "fit"
9. **Verify** · ops `measure.xray`, `image.segment` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the readings of Reading the numbers above pass · search: "how it is verified", "x-ray"
10. **Finish and tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "real to sim delivery", "render"
### Assemble by merge
Merge room, then objects, then light. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: the camera is trunk's; else `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two reconstructions) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
