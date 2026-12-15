# measure.trace

Render Box operation · `op:measure.trace`

Scores what a program drew against what the golden program drew, from their object logs, not their pixels: trace is the run's out/trace.json and reference the golden run's, each a render.trace.v1 log that blender.render, manim.render...

- Source: ops.py (OPS['measure.trace'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: compare traces, measure.trace, trace verification, 运行轨迹对比

## Guidance

Scores what a program drew against what the golden program drew, from their object logs, not their pixels: trace is the run's out/trace.json and reference the golden run's, each a render.trace.v1 log that blender.render, manim.render and web.capture write with trace: true ({width, height, fps, up?, ground?, set?: {min, max}, frames: [{t, frame, camera?: {pos}, elements: [{id, kind: text|box, type, text?, font_px?, box: [x, y, w, h] in pixels, color, opacity?, world?, culled?}]}]}). Frames pair by time (min_frames of the reference's, default 0.9, must pair: a blocker); elements pair by likeness (box IoU, same text, same type). Lanes, each an F1 over all frames: text (the drawn strings), layout (pairs whose boxes overlap at IoU min_iou, default 0.5), type, colour (same type and CIE76 within max_delta_e, default 10) and spatial (the share of the reference's left-right and above-below orders its elements' partners keep). The score is the mean of those F1s, so the golden program's own log scores 1. Blockers: something drawn (an empty log scores 0); no element jumping more than max_jump (default 0.25 of the frame) in one frame where its reference partner does not; the camera above the reference's ground and inside its set bounds, when declared. Warnings: an element frozen where its partner moves (min_motion, default 0.02 of the frame) and elements wholly off frame. Culled elements (behind the camera or outside its view) are not counted. min_f1 (default none) makes a low lane a failed warning. Anything drawn by a path the log does not see (raw pixels, putImageData, a texture's own picture) escapes it: pair this with measure.visual. measure.layout reads the same log for text cut off, overlap, safe area, size and contrast. Writes out/metrics.json with each lane's precision, recall and F1 and where each problem is. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for object logs against a golden program's. Not for pixel comparison: use measure.visual.

## Choice

- Best for: object logs against a golden program's
- Not for: pixel comparison
- Instead: `measure.visual`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['measure.trace'] guidance
- Evidence (costs, estimate): design estimate: two JSON object logs compared frame by frame in plain Python
- Evidence (limits, row): ops.py OPS['measure.trace'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.visual'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.trace: writes out/metrics.json
- uses [boxes](../tool/boxes.md) (`tool:boxes`): ops.py row measure.trace: its guidance names boxes

## Linked from

- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Manim Mobject bounds for recorded elements](https://docs.manim.community/en/stable/reference/manim.mobject.mobject.Mobject.html) · Reviewed 2026-12-12 · measure.trace compares timed object logs. The Manim recorder maps get_left, get_right, get_top and get_bottom to pixel boxes. The scorer pairs elements using overlap, type and text and checks min_iou and max_jump.
  **Limit** · Only recorded elements participate. A matching trace can miss unlogged drawing or compositing changes. Inspect rendered pixels separately.
