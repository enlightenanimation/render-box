# video.grade_match

Render Box operation · `op:video.grade_match`

Grades a clip or a picture to a reference picture or clip with a learned colour model (ModFlows, MIT), using the CPU on a required GPU worker, and gives the grade back as a LUT so it stays editable.

- Source: ops.py (OPS['video.grade_match'])
- Status: offered
- State: world_source
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: color transfer, match colors, video.grade_match, 色彩匹配

## Guidance

Grades a clip or a picture to a reference picture or clip with a learned colour model (ModFlows, MIT), using the CPU on a required GPU worker, and gives the grade back as a LUT so it stays editable. Writes out/grade.cube (33 points, for FFmpeg lut3d, DaVinci Resolve or any editor), out/graded.mp4 (out/graded.png for a picture; the sound is kept) and out/report.json (mean Lab of the shot, the result and the reference). strength (0 to 1, default 1) is how far it goes: each channel of the result's mean is held to that share of the way from the shot to the reference, and kept_of_the_move in the report says how much of the model's own move was left (a dark shot of lightness 27.4 came out at 22.2 for a reference of 22.9). Send 0.5 and 1 as items and compare by eye. One grade is fitted to the whole shot (nine frames over its length), so it does not flicker; grade one shot a call, and reuse the .cube on the same setup. Limits: it moves colour only, so it cannot relight; a far brighter reference lifts noise; check skin. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world source. Kept in a world, its outputs are source that people and agents go on editing; a merge merges them by unit or by line. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row video.grade_match: its guidance names ffmpeg

## Linked from

- [Grade footage with measured code baked into a 3D LUT](../method/grade-footage-with-code-baked-into-a-cube-lut.md) (`method:grade-footage-with-code-baked-into-a-cube-lut`) alternative to this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Color Transfer with Modulated Flows](https://arxiv.org/html/2503.19062v1) · Reviewed 2026-12-12 · video.grade_match — The paper transfers image colour distributions using a flow. The worker fits a single grade over the shot and emits a 33-point editable LUT.
  **Limit** · The worker computes the grade on CPU within the hosted GPU route. Review skin tones and clipping at multiple strengths. A single color transform cannot move lights.
