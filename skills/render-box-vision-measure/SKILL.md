---
name: render-box-vision-measure
description: "Compare render replays, hard cuts, DINOv2 likeness and image-text alignment. Use Render Box's CPU vision tools as measuring instruments with thresholds (MediaPipe pose, hands and face, Depth Anything V2 Small, YuNet and SFace, ByteTrack trackers, PySceneDetect, vmaf, OpenCV optical flow, Tesseract). Load it before any gate needs a number about a picture: acting and limb quality, identity, depth layers, cuts, camera moves, flicker or encode quality."
---

# Vision instruments on Render Box

Read `render-box` first for the call flow. These tools measure pictures; they never make the film. Every overlay
they draw (skeletons, boxes, flow arrows, depth maps) is evidence for a gate and lives under `qc/`, never in a shot:
frames are film, not slides, so no measurement chrome, panel or label may reach a delivered frame.

An instrument is trusted only after it separates a known good clip from a known broken one. A number without the
frame that produced it is not evidence: every report names its worst frame, and you look at that frame.

## Where they run

`sandbox.run` with a `bash` entry, on the open and the hosted image. Python with OpenCV and MediaPipe is `/opt/tools/venv/bin/python`; with torch and Transformers,
`/opt/tools/ml/bin/python`. Set `HOME=/work/home HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1`. Decode frames with `ffmpeg`
inside the same script (`-vf fps=24` to PNG) rather than through Python video readers: supervision has no PyAV here.

## The instruments

| Instrument and file | Measures | Starting threshold (calibrate, then freeze) |
| --- | --- | --- |
| Pose Landmarker lite or full, `/opt/tools/models/pose_landmarker_full.task`, VIDEO mode | jitter: mean second difference of landmarks over shoulder width, as a ratio to a reference clip; limb-length CV from world landmarks; foot slide in stance frames | jitter ratio at most 1.5; any limb CV over 0.10 flags; foot slide over 0.02 body heights a stance second flags (static camera only) |
| Hand Landmarker, `/opt/tools/models/hand_landmarker.task`, `num_hands: 2` (recipe 7) | hands per frame against the shot card; bone-length CV; count flips | count equals the card on 95% of frames; CV over 0.10 or a flip inside 6 frames flags |
| Face Landmarker, `/opt/tools/models/face_landmarker.task`, `output_face_blendshapes: True` (recipe 6) | mouth aperture (`jawOpen`, or inner-lip gap over eye distance) against audio RMS; expression blendshapes | best lag within ±1 frame and peak correlation at least 0.4 over ±0.3 s |
| YuNet `opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx` + SFace `opencv-zoo/face_recognition_sface/face_recognition_sface_2021dec.onnx` | identity: cosine of aligned 128-d features against the character's reference sheet | median at least 0.50 passes, 0.363 to 0.50 goes to review, under 0.363 fails |
| Depth Anything V2 Small, `/opt/tools/models/depth-anything-v2-small` | relative depth (nearer is larger, not metres) at 518 px; depth layers for the not-slide check; parallax on mattes | at least 3 occupied depth bands outside declared shallow-focus exemptions |
| ByteTrack (`trackers`) on `supervision.Detections` | identity switches of a tracked subject across a shot | 0 switches for a named character; lost on under 5% of frames |
| PySceneDetect `ContentDetector` | cut frames against the edit's OTIO or `edit/cuts.json` | every planned cut found within ±2 frames; no unplanned cut |
| `vmaf` (`/opt/tools/bin/vmaf`, Y4M in) | delivered encode against the master | pooled mean at least 93, minimum frame at least 80 |
| OpenCV `calcOpticalFlowPyrLK` + `estimateAffinePartial2D` | camera move per frame (tx, ty, rotation, scale) against `camera.json` | Pearson r at least 0.9; end error under 5% of width; lag within ±3 frames; RANSAC inliers under 0.5 means do not judge |
| OpenCV Farneback flow, warp residual (recipe 8) | flicker and warping between frames | a frame over 3x the shot's median residual flags |
| Tesseract (`tesseract` on PATH) | text in frame (the not-slide OCR check) | any word of 3 or more letters at confidence 80 or more, not on the diegetic list |

Learned likeness is an op, not a script: `measure.visual` with `lanes` naming `lpips` (LPIPS v0.1 on AlexNet, 0 the
same picture, about 0.1 a visible change; limit `max_lpips`) and `dino` (cosine of DINOv2 ViT-S/14 embeddings, 1 the
same look; limit `min_dino`) for look-dev and anchor similarity. DINO holds through small moves and relights that sink
SSIM and drops when subject, style or layout changes; pair it with a pixel lane, never let it gate alone. Not installed
yet: RAFT, SyncNet, CLIP. When a gate names one, report `not_measured` with that reason; never substitute another
score under its name. Depth Anything V2 Base, Large and Giant are non-commercial and are never used.

## Replay, editing rhythm and prompt alignment

- `measure.replay` takes `record` and `rerun`, two distinct uncached records of the same inputs, op and version.
  Compare hashes for deterministic output. With `mode` set to `tolerance`, pair each changed output in `first`
  and `second` in the same order and declare tolerances up front. Inspect `replay.first_divergence` in
  `out/metrics.json`. A cache hit supplies no replay evidence.
- `measure.cuts` takes `video` and hard cut times in seconds as `cuts`. Leave dissolves out. Read missed and
  spurious frames in `out/metrics.json` against the timeline. A brief flash that returns within two frames is
  spurious. Check the source edit before changing the default two-frame tolerance.
- `measure.text_match` takes one video or ordered pictures as `candidate`, a one-item `prompt` list and optional
  `negatives`. Inspect each sampled frame's nearest text in `out/metrics.json`. Reject flat frames and caption
  shortcuts. A high prompt share ranks candidates only alongside measured visual checks.

## Object logs: measure.trace and measure.layout

A program-drawn frame can be graded from what it drew, not only from its pixels. `blender.render` and `manim.render`
with `trace: true` also write `out/trace.json` (`render.trace.v1`): per frame, every drawn object's on-screen box,
type, colour and text, and the camera's position (Blender culls what is behind the camera or out of view, so it never
counts). Render the golden program the same way, then call `measure.trace {trace, reference}`: text, layout, type and
colour F1 and the share of left-right and above-below orders kept, averaged into the score (the golden log scores 1,
an empty one 0). It blocks on teleports (a jump over a quarter of the frame where the reference does not jump) and on a
camera under the reference's `ground` or outside its `set` (a Blender scene declares them as `scene["trace_ground"]`
and `scene["trace_set"]`). `measure.layout` reads the same log for clipped, overlapping, small or low-contrast text.
Anything drawn by a path the log cannot see (raw pixels, a texture's own picture, `putImageData`) escapes it, so pair
it with `measure.visual` on the frames. **Next work:** `web.capture` writes no log yet. HyperFrames gives the worker no
checked channel out of the page; the two routes are its console forwarded by `hyperframes render`, or a puppeteer
pass over the plan's compiled page that reads each element's box, colour and text per frame. Until then, use
`measure.visual` on a page's frames.

## Inputs

- The clip (or still) and its shot card (`studio.shot.v1`: fps, `duration_frames`, `holds`, `exempt`, lens, move).
- A reference: the previs render or `camera.json` for camera checks, the character's reference sheet for identity,
  a rendered or approved clip of similar motion for jitter, the master for vmaf.
- For lip sync, the line's audio and its placement frame.

## Artefacts

- `qc/<shot>/measure_report.json`, a kit `studio.report.v1` envelope (start from
  [`measure-report.json`](measure-report.json)): one `checks` entry per instrument, `{id, kind, status, value, limit,
  where: [{t0, t1}], tool}`, with the worst frame, frames measured, series file and self-test as extra fields, and
  `blockers_failed` recomputable from `checks`. The recipes' printed JSON is working evidence until you write it here.
- `qc/<shot>/<instrument>_worst.png`: the worst frame, with the measured region cropped at 2x.
- Contact sheets from the kit: `argv: ["sheets", "contact", "sheet.json"]` (also `side-by-side`, `cut-strip`,
  `onion-skin`, `crop`, `guides`, `metric-plot`, `shot-lengths`, `scopes`); each PNG has a sidecar JSON of every tile's frame and timecode.

## The loop

1. **Name the claim** ("Mara's left forearm keeps its length", "the camera pans 12 degrees right in 6 s") and pick the
   one instrument in the table that measures it. One claim, one instrument, one number.
2. **Self-test the instrument** on a known good clip and a planted fault (audio shifted 300 ms, another character's
   face, a 30-frame freeze, a reversed pan). If it cannot tell them apart, it cannot gate; say so.
3. **Decode and measure** in one `sandbox.run` (recipes in [`recipes.md`](recipes.md)): every frame for motion,
   1 fps for identity and OCR. MediaPipe VIDEO mode needs strictly increasing `timestamp_ms = round(i * 1000 / fps)`.
   Convert OpenCV's BGR to RGB before `mp.Image`; handedness and left/right blendshapes are the subject's, so a
   mirrored frame swaps them.
4. **Read the worst frame.** Pull it (`video.frames {video, times: [t]}`) and look: does the picture show the defect
   the number claims? A limb CV spike on an occluded arm is the instrument failing, not the acting.
5. **Calibrate** on 5 to 10 approved artefacts and 5 known bad ones: set each cut at the midpoint between the two
   distributions, write it into the report's `thresholds`, and freeze it for the project. Stylised faces often defeat
   YuNet and SFace; a face that is not found is `not_applicable` with that reason, never a pass.
6. **Report** the value, the threshold and the worst frame, per shot. The stage gate decides; this skill measures.

The kit's picture checks run the same way, through `studio_main.py`: `argv: ["picture", "picture.json"]` gives
`colour_luma_p2:<shot>`, `colour_luma_p98:<shot>` and `colour_hue:<shot>` (against `look/colour_script.json`'s
`targets`), `hue_follow`, `seam:<id>` and `pose_jitter`, `pose_limbs`, `pose_hands` (from your `studio.pose.v1`
JSON), each from the spec field that feeds it; `argv: ["not-slide", "not_slide.json"]` gives `pixel.ocr`,
`pixel.rectangle`, `pixel.depth` and `pixel.static` after the `lint.*` rows. `not_slide.json` is `{schema:
"studio.not_slide_in.v1", card: "shots/<id>.json", props: "props.json", video: <clip>, depth?: [<16-bit PNGs from
recipe 4>]}`; the same file name is used by every picture and generator skill.

## The gate (when an instrument feeds one)

- **Numbers first.** A measured fail on a blocker fails the stage before any vote. `not_measured` on a required
  instrument is a fail, not a skip.
- **Reviewers** see the contact sheet (12 to 16 tiles with burned timecodes), the worst-frame crops and the metric
  plot, and answer whether the number matches what is visible, citing a frame. A reviewer who disagrees sends the
  instrument back to step 4, not the shot to a pass.
- **Pass:** every instrument under its threshold, then the stage's own 2 of 3 vote. **On fail**, name the frames
  (`fix.frames: [a, b]`) so only that span is redone.

## Rules that matter most

- **Measure motion with the camera still, or subtract it.** Foot slide and jitter under a camera move are camera.
  Mask the subject (MediaPipe segmentation or `video.segment`) before measuring background flow.
- **Ratios beat absolutes.** Jitter and residual are judged against a reference clip of the same kind of motion.
- **Relative depth is relative.** Depth Anything gives order, not metres; compare bands within a frame only.
- **Align before vmaf.** Same size, frame rate and first frame, or the score is meaningless.

## Worked example (illustrative numbers)

Shot S07, route C, 6 s, 144 frames at 24 fps, 1280x720. Planned: a 12 degree pan right on a 35 mm lens, 36 mm wide
sensor, so f = 35 / 36 x 1280 = 1244 px and the image moves about 1244 x 0.209 rad = 260 px. Flow measured 248 px
(end error 12 px, 0.9% of width), r 0.96, lag 1 frame, inliers 0.78: pass. Pose full found a pose on 141 of 144
frames; jitter ratio against the previs clip 1.3: pass; left forearm CV 0.14 from frame 88 to 97: flag. Frame 92's
crop shows the forearm stretching through the table: a real fault, so this candidate is rejected and the next of
three is measured. SFace median against the reference sheet 0.58: pass.

## Do not
- Put a measurement overlay, skeleton or box into a delivered shot or a board.
- Average a metric over a clip without keeping its worst frame.
- Treat an undetected face, hand or pose as a pass.
- Read supervision's video helpers (no PyAV here) or load `opencv-python` over the image's OpenCV.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).
