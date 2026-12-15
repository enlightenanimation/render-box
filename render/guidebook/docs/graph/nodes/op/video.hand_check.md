# video.hand_check

Render Box operation · `op:video.hand_check`

Reads the hands in a picture or in a clip's stills (subject; a still every every_s, default 0.5, at most max_stills) and says which to look at: MediaPipe's Hand Landmarker (Apache-2.0, 0.01 GB, already in the image), on CPU, up to...

- Source: ops.py (OPS['video.hand_check'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.hand_check, 手部检查

## Guidance

Reads the hands in a picture or in a clip's stills (subject; a still every every_s, default 0.5, at most max_stills) and says which to look at: MediaPipe's Hand Landmarker (Apache-2.0, 0.01 GB, already in the image), on CPU, up to max_hands hands a still (default 2). Writes out/report.json: for each still its hands (handedness, the landmarker's score, fingers_ok of 5, and problems: a finger bone out of proportion to the palm, a joint bent past 120 degrees, two fingertips in one place, a low score) and a status: ok, implausible, no_hands, or, given expect_hands (the number of hands the frame should show), not_read when fewer are found and extra_hand when more; stills_to_look_at lists the times. A measure, not a verdict: the landmarker fits a five-fingered hand to what it sees, so it cannot count a sixth finger, and on drawn, covered or malformed hands it often finds nothing, which is why a missing expected hand is not_read and never a pass. The limits are design values, not measured on filmed hands. Run it on every hero frame with a visible hand before the frame is approved. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for finding implausible hands in stills. Not for repairing them: use video.hand_repair.

## Choice

- Best for: finding implausible hands in stills
- Not for: repairing them
- Instead: `video.hand_repair`
- Costs: cpu on cpu, start 45.0 s, 0.3 s per input_second (estimate)
- Limits: 5, at most max_stills) and says which to look at; 01 GB, already in the image), on CPU, up to max_hands hands a still (default 2); each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Model: MediaPipe Hand Landmarker
- Evidence (best_for, row): ops.py OPS['video.hand_check'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one Hand Landmarker pass a still on CPU, two stills a second of clip; untimed until an image build
- Evidence (limits, row): ops.py OPS['video.hand_check'] params and guidance
- Evidence (instead, row): ops.py OPS['video.hand_repair'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [hand_landmarker.task](../tool/hand-landmarker-task.md) (`tool:hand-landmarker-task`): ops.py row video.hand_check: its guidance names Hand Landmarker
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.hand_check: its guidance names MediaPipe

## Linked from

- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MediaPipe Hand Landmarker](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker) · Reviewed 2026-12-13 · video.hand_check reads 21 landmarks a hand with MediaPipe's Hand Landmarker and tests each finger's proportions and bends.
  **Limit** · The landmarker is trained on real hands and finds nothing on many drawn, covered or malformed ones: a hand expected and not found is not_read, never a pass.
