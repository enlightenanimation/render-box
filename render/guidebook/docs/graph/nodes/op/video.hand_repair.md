# video.hand_repair

Render Box operation · `op:video.hand_repair`

Repairs wrong hands through a whole clip.

- Source: ops.py (OPS['video.hand_repair'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: video.hand_repair, 视频手部修复

## Guidance

Repairs wrong hands through a whole clip. Every frame is read as video.hand_check reads a still (MediaPipe's Hand Landmarker, the same limits); a hand is repaired on the frames where it is implausible, or missing between frames that have it, and frames that pass are not changed. The repair is HandRefiner's method: Stable Diffusion 1.5 inpainting (CreativeML OpenRAIL-M, which allows commercial use and lists banned uses; 2.13 GB) under HandRefiner's hand-depth control (Apache-2.0, 0.72 GB), at control strength 0.55, on a GPU machine. The depth picture is drawn from the landmarker's 21 points, not from HandRefiner's fitted MANO mesh, whose licence is non-commercial: how well the control follows it is unmeasured. video is the clip (one shot, at most max_frames frames, default 300, never more than 900). Each hand is followed, cut with margin (default 0.4), repaired at size pixels (default 512) with the same seed on every frame, steadied over steady_frames neighbouring repaired frames (default 3) and feathered back; the sound is the source's. Writes out/repaired.mp4 and out/report.json: hand_check_before and hand_check_after (frames_failing and pass_rate), flicker (steady true or false) and hands_under_60_px (HandRefiner recommends hands of at least 60 pixels: upscale first). A clip whose hands all pass writes only the report, with repaired false. A hand the landmarker never finds is not seen and not repaired, and it cannot count a sixth finger: look at the clip. The weights are not in the image: a machine pulls them the first time (2.86 GB), and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED. Built and tested with a stand-in model only: no real repair has run, and its speed is unmeasured. It takes no consent record: it changes nobody's identity, face or words, only a hand's shape where the hand check fails. This image's default video is H.264 (x264) with AAC in MP4. State: files. A file selected for reuse as a source asset is taken whole, never merged. Best for repairing wrong hands through a clip. Not for only finding them: use video.hand_check.

## Choice

- Best for: repairing wrong hands through a clip
- Not for: only finding them
- Instead: `video.hand_check`
- Costs: cpu on g4, l4, start 45.0 s, 25.0 s per input_second (estimate), 8 GiB VRAM
- Limits: video is the clip (one shot, at most max_frames frames, default 300, never more than 900); wall 3600 s
- Model: MediaPipe Hand Landmarker
- Evidence (best_for, row): ops.py OPS['video.hand_repair'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one twenty-step inpaint for every failing hand frame, none for a clip that passes; untimed until a machine holds the weights
- Evidence (limits, row): ops.py OPS['video.hand_repair'] params and guidance
- Evidence (instead, row): ops.py OPS['video.hand_check'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [hand_landmarker.task](../tool/hand-landmarker-task.md) (`tool:hand-landmarker-task`): ops.py row video.hand_repair: its guidance names Hand Landmarker
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.hand_repair: its guidance names MediaPipe

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [HandRefiner: refining malformed hands by diffusion-based conditional inpainting](https://github.com/wenquanlu/HandRefiner) · Reviewed 2026-12-13 · video.hand_repair uses the method's hand-depth control over a Stable Diffusion 1.5 inpaint at the README's control strength 0.55, on each failing frame.
  **Limit** · The method fits a MANO mesh (non-commercial licence) for its depth picture; video.hand_repair draws the depth from 21 landmarks instead, which the control model was not trained on. Hands under 60 pixels are not recommended.
- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) · Reviewed 2026-12-13 · video.hand_repair reads every frame as video.hand_check does and repairs only the frames whose hand fails.
  **Limit** · The landmarker fits a five-fingered hand to what it sees: it cannot count a sixth finger, and a hand it never finds is never repaired.
