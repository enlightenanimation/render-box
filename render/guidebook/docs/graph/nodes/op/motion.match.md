# motion.match

Render Box operation · `op:motion.match`

Picks and joins clips from the image's open motion library along a path.

- Source: ops.py (OPS['motion.match'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: match motion, motion library search, motion.match, 动作匹配

## Guidance

Picks and joins clips from the image's open motion library along a path. path is a JSON file (render.motion_path.v1): points [{at: [x, y] in metres on the ground, intent: what the figure does from there in words (walk briskly, run, sneak, wave, sit, idle), pace_mps?, hold_s? (stand there doing the intent first), go? (how it travels on, when that differs from the hold's intent), face_deg? (heading for a hold: 0 is +Y, 90 is -X, 180 is -Y, a figure's front at rest)}], fps (24, 25, 30, 48, 50, 60; default 30), blend (crossfade frames, 6 to 30, default 8), start_deg. Each stretch takes the travelling clip whose words and speed best fit its intent, entered at its frame nearest the last pose, aimed at the next point from where the figure is, re-aimed at least every 4 s; a hold takes a standing clip. Writes out/strips.json (render.motion_strips.v1: clip, in, out source frames, start timeline frame from 1, blend, heading_deg, at), out/motion.json (render.motion.v1 on the library skeleton, for measure.motion) and out/report.json (each choice's text and speed fit, how far the figure ends from each point, the worst seam's acceleration over the motion's own 95th percentile, jerk, skate, penetration, the clips' licences). Give strips.json to motion.retarget to put it on a figure. An image without the library refuses NOT_IN_IMAGE. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for joining library clips along a path. Not for your own mocap file: use motion.retarget.

## Choice

- Best for: joining library clips along a path
- Not for: your own mocap file
- Instead: `motion.retarget`
- Costs: cpu on cpu, start 45.0 s, 3 s per call (estimate)
- Limits: An image without the library refuses NOT_IN_IMAGE; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['motion.match'] guidance
- Evidence (costs, estimate): design estimate: the library's index and features read, one nearest-pose search per strip, a join; not yet measured
- Evidence (limits, row): ops.py OPS['motion.match'] params and guidance
- Evidence (instead, row): ops.py OPS['motion.retarget'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Simon Clavet on motion matching and trajectory selection, GDC 2016](https://media.gdcvault.com/gdc2016/Presentations/Clavet_Simon_MotionMatching.pdf) · Reviewed 2026-12-12 · motion.match takes path with ground points, intent, optional pace_mps, hold_s and blend. It filters clips using words and speed, chooses a pose-compatible entry and crossfades the strips.
  **Limit** · The talk explains trajectory and motion matching. This local discrete library selector has its own scoring and joins. Inspect turn transitions and planted feet.
