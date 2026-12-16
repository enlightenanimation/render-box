# video.steady_style

Render Box operation · `op:video.steady_style`

Stops a painted or drawn look from flickering, in numpy on CPU: frames painted one at a time (image.paint, image.watercolour, image.hatch or any filter) are carried along the motion of the footage they were painted from, so strokes stay...

- Source: ops.py (OPS['video.steady_style'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.steady_style, 风格化视频防闪烁

## Guidance

Stops a painted or drawn look from flickering, in numpy on CPU: frames painted one at a time (image.paint, image.watercolour, image.hatch or any filter) are carried along the motion of the footage they were painted from, so strokes stay on the surface as it turns. source and styled each name 2 to 120 pictures, the same count and size, in order: the plain frames and their painted versions. Each frame's motion is found from the source by block search (block 8 or 16 px, default 8; search px each way, default 6). Where a block's match is good (mean difference at most tolerance, default 12 of 255) the frame becomes strength (default 0.8) of the last result moved along the motion plus the rest of its own painted frame; elsewhere, newly seen ground and occluded edges, the painted frame shows as it is. A frame whose whole match is worse than cut (default 30) starts a new shot. Raise strength for calmer paint, lower it if strokes smear. Writes out/frames/0001.png and on, and out/steady.json (flicker before and after, measured along the motion, and the resets). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for stopping painted looks flickering. Not for camera shake: use video.stabilize.

## Choice

- Best for: stopping painted looks flickering
- Not for: camera shake
- Instead: `video.stabilize`
- Costs: cpu on cpu, start 45.0 s, 4 s per image (estimate)
- Limits: source and styled each name 2 to 120 pictures, the same count and size, in order; Where a block's match is good (mean difference at most tolerance, default 12 of 255) the frame becomes strength (default 0; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['video.steady_style'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a block search of 169 places a 1080p frame
- Evidence (limits, row): ops.py OPS['video.steady_style'] params and guidance
- Evidence (instead, row): ops.py OPS['video.stabilize'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row video.steady_style: its guidance names numpy

## Linked from

- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Lai et al., Learning Blind Video Temporal Consistency (ECCV 2018)](https://arxiv.org/abs/1808.00449) · Reviewed 2026-12-14 · video.steady_style follows the paper's idea of warping the previous output along the source's motion and keeping the per-frame result where the warp fails; it uses block search, not the paper's network, in Render Box's own numpy.
  **Limit** · Block motion is coarse: thin moving parts and edges fall back to the frame's own paint, and a strength near 1 smears strokes over long shots.
