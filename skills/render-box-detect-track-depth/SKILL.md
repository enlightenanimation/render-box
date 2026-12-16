---
name: render-box-detect-track-depth
description: Find objects, follow one through a clip and measure relative depth on Render Box with sandbox.run (RF-DETR Small and Seg Small, the VitTrack tracker in OpenCV, Video Depth Anything Small, supervision). Load it when a person asks for boxes or masks of everyday objects, a tracked point on a moving subject, or a depth map of footage, after render-box-vision-measure and before you trust any of the three.
---

# Detect, track and depth on Render Box

Read `render-box` first for the call flow and `render-box-vision-measure` for how a measurement becomes evidence.
These tools measure pictures; they never make the film. Every box, mask and depth map is evidence and lives in a
report folder, never in a shot: frames are film, not slides, so no box, label or overlay reaches a delivered frame.

No op of its own for these three; they run in `sandbox.run` with a `bash` entry on the open and the hosted image, from the
image's second tool group, whose build runs one small check of each; the recipes here have not been run. Probe first:
`ls /opt/tools/models/rf-detr /opt/tools/models/video-depth-anything-small`. For a shot's depth in one call, use
`video.depth` (16-bit lossless depth and a clip to look at). For a matte of a named
thing through a clip, use `video.segment {video, labels: ["rubber duck"]}`: it writes `out/mask_NN` (`.mp4`, or `.webm` on
the open image) and `out/cutout_NN.webm` per object. A label can bring back only the head of someone half hidden: send a
`prompts` file with a box round all of them, or a point on each part that shows. For a box around any phrase you can write
("a red car"), use the `image.detect` op instead (Grounding DINO tiny, text prompted); RF-DETR below knows only the
object classes it was trained on.

## Where the tools are

| Tool | Where | Does |
| --- | --- | --- |
| rfdetr 1.12.1, rf-detr-small, rf-detr-seg-small | `/opt/tools/ml/bin/python`, weights in `/opt/tools/models/rf-detr/` | boxes (`RFDETRSmall`), boxes with masks (`RFDETRSegSmall`) |
| vittrack-2023sep | `/opt/tools/models/opencv-zoo/object_tracking_vittrack/`, used from `/opt/tools/venv/bin/python` | follows one box from its first frame through `cv2.TrackerVit` |
| video-depth-anything-code, video-depth-anything-small | `/opt/tools/models/video-depth-anything-small/` (code in `src/`) | relative depth per frame, steady across frames |
| opencv-python-headless | `/opt/tools/ml/bin/python` | the OpenCV that RF-DETR and the depth model load |
| `supervision` | `/opt/tools/venv` (no video readers: it has no PyAV) | `Detections` objects for `render-box-vision-measure`'s ByteTrack |
| `torch`, torchvision | in `/opt/tools/ml`: CPU builds in the open image, the CUDA build in the hosted one (a `sandbox.run` still runs on a CPU machine there) | the runtime of RF-DETR and the depth model |

The larger RF-DETR sizes (`rfdetr_plus`) and the larger depth models are not in the image, on
licence grounds.

## Fast paths

1. **Boxes on frames** ([`recipe.sh`](recipe.sh) and [`detect.py`](detect.py)): `sandbox.run {runtime: "bash",
   entry: "recipe.sh", argv: ["clip.mp4", "24"]}` with inputs `recipe.sh`, `detect.py` and the clip. It decodes at
   24 frames a second with `ffmpeg`, runs RF-DETR Small at threshold 0.3 and writes `out/detections.json`: per frame a list of
   `{box: [x1, y1, x2, y2] pixels, score, class_id}` (`class_id` is the COCO index). Use `RFDETRSegSmall` when you need `det.mask`, one mask per box.
2. **Follow one subject**: take a box from step 1 on the frame where it is clearest, then in the tool venv:
   `params = cv2.TrackerVit_Params(); params.net = ".../object_tracking_vittrack_2023sep.onnx"; tracker =
   cv2.TrackerVit_create(params); tracker.init(frame, (x, y, w, h))`, and for each later frame `ok, box =
   tracker.update(frame)`. Boxes here are `(x, y, w, h)`, not corners.
3. **Relative depth**: in `/opt/tools/ml/bin/python`, put `/opt/tools/models/video-depth-anything-small/src` on
   `sys.path`, `from video_depth_anything.video_depth import VideoDepthAnything`, build `VideoDepthAnything(encoder="vits",
   features=64, out_channels=[48, 96, 192, 384])`, load `video_depth_anything_vits.pth` with `weights_only=True` (`model.load_state_dict(state, strict=True)`, then `model.eval()` and `torch.inference_mode()`), then
   `depths, _ = model.infer_video_depth(frames, 24, input_size=280, device="cpu", fp32=True)`. `frames` is a
   uint8 RGB array `(n, h, w, 3)`; `depths` is `(n, h, w)` floats. Set `torch.set_num_threads` to the core count.
4. **Follow a flat surface** (a screen, a sign, a wall) with one call instead of a script: `video.planar_track
   {video: "clip.mp4", quad: ["120,80", "240,80", "240,180", "120,180"]}`, the four corners on `ref_frame` (default
   0), clockwise from the top left. It writes `out/track.json`, for every frame the corners and the 3x3 matrix from
   the reference frame, and `out/check.png` to look at. `feature_region: "ring"` (default) takes points around the
   quad, for a screen whose picture changes; `"inside"` for a printed surface. The call fails when the quad does not
   come home within `max_drift_px` (default 1.5) or a frame keeps fewer than 12 points. Then `video.corner_pin
   {video: "clip.mp4", track: "track.json", insert: "screen.png"}` lays a picture or a clip on it (`out/pinned.mp4`,
   `out/pin.json`, `out/check.png`): `fit` is `cover`, `contain` or `stretch`, `feather` softens the edge. It is the
   warp and the blend only: anything crossing in front is covered, and blur, reflection and grain are yours to match.
   It runs only on an image that carries its label; an older image answers that the operation is unavailable.

## Mistakes people make

- **Reading depth as metres.** It is relative depth: compare layers by order and ratio, never in units.
- **Asking RF-DETR for anything off its class list.** It was trained on a fixed class list, so use `image.detect` with a phrase for anything else.
- **Trusting a tracker for a whole clip.** It drifts and cannot recover a lost subject: check the box every few
  seconds, or re-detect and re-initialise.
- **Passing BGR to the depth model.** OpenCV reads BGR; convert to RGB first.
- **Decoding with a Python video reader.** Use `ffmpeg` to PNG frames, as `render-box-vision-measure` does.
- **Running detection on every frame of a long clip.** It costs 0.885 CPU seconds a 640 by 480 frame (amd64): sample
  1 frame in 6 first, and cut the clip with `ffmpeg` before the depth model, which costs 1.21 CPU seconds a frame.

## Prove it

- Detection: the count of frames with a detection, and the worst frame (lowest score above threshold) looked at.
  Draw boxes onto a copy in `qc/`, never the film. A detector is trusted only after it separates a frame that holds
  the object from one that does not.
- Tracking: run it first on a clip where you know the path. The image build tracked a white square moving across
  noise for 60 frames and ended 0.71 px from its centre (its pass line was 12 px).
- Depth: output shape equals frame count by height by width, every value finite, standard deviation above zero; look
  at one frame's depth map as a picture next to its source.

## Cannot do

No identity of people (see `render-box-identity`), no reading of faces or intent, no metric depth, no segmentation
by phrase with these tools (`image.segment` and `video.segment` do that), no GPU speed, no model training. Detection quality on real footage was not
measured by the repository: its numbers come from synthetic frames.

## Do not

- Do not report a score as accuracy. Report the threshold, the counts and the frames you looked at.
- Do not look for the larger depth models or `rfdetr_plus`: they are not installed, because their licences are non-commercial or not permissive.

## Choosing and checking image components

For a moving camera, `alicevision` finds and matches features across frames before solving poses. Check reprojection error and the number of registered views. Tracks confined to a moving subject can give a plausible camera path that slides against the background.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with the clip and `world.render.json` · check: the target is written first, for example the tracked box stays on the object across the clip; `world_files` lists every path the recipe names · search: "detect, track and depth", "detect objects"
2. **Detect** · ops `image.detect` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: boxes on the first frame · search: "detect", "object boxes"
3. **Track** · ops `video.segment` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the mask follows the object · search: "track", "segment video"
4. **Depth** · ops `video.depth` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: relative depth reads near to far · search: "depth", "relative depth"
5. **Lay out the parts on trunk** · ops `sandbox.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `image.detect`, `video.segment`, `video.depth` · world `world_branch {world_id, name}` per part: `boxes`, `masks`, `depth` · check: `boxes` writes `track/boxes.json` (detections); `masks` writes `track/masks.json` (tracked masks); `depth` writes `track/depth.json` (depth); each passes its own check alone · search: "track", "depth"
7. **Assemble by merge** · ops `sandbox.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge tracks"
8. **Branch and compare** · ops `video.depth` · world `world_branch {world_id, name}` per alternative (two detectors), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "detector"
9. **Verify** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Prove it above passes · search: "how it is verified", "prove it"
10. **Finish and tag** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "detect, track and depth delivery", "measure"
### Assemble by merge
Merge boxes, then masks, then depth. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: measurements never merge by hand: rerun on trunk (`recompute`). Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two detectors) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
