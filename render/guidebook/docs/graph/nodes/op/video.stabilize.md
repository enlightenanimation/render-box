# video.stabilize

Render Box operation · `op:video.stabilize`

Steadies hand-held footage by shifting each frame: the move between neighbouring frames is measured (phase correlation, up to range_px pixels: 16 by default, or 32, 48 or 64), the path is smoothed over about a second, and FFmpeg's crop...

- Source: ops.py (OPS['video.stabilize'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.stabilize, 视频防抖

## Guidance

Steadies hand-held footage by shifting each frame: the move between neighbouring frames is measured (phase correlation, up to range_px pixels: 16 by default, or 32, 48 or 64), the path is smoothed over about a second, and FFmpeg's crop (LGPL) puts each frame on it. Shifts only: it does not turn or zoom a frame, and it does not remove a rolling shutter or motion blur. edge says what fills the border that opens (mirror by default). Writes out/stable.mp4 (or the container named), sound kept. Judge it with measure.motion before and after. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for steadying hand-held footage. Not for painted-look flicker: use video.steady_style.

## Choice

- Best for: steadying hand-held footage
- Not for: painted-look flicker
- Instead: `video.steady_style`
- Costs: cpu on cpu, start 45.0 s, 2.0 s per input_second (estimate)
- Limits: the move between neighbouring frames is measured (phase correlation, up to range_px pixels; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['video.stabilize'] guidance
- Evidence (costs, estimate): design estimate, not a live call: block matching on every frame at 1080p
- Evidence (limits, row): ops.py OPS['video.stabilize'] params and guidance
- Evidence (instead, row): ops.py OPS['video.steady_style'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row video.stabilize: its guidance names ffmpeg

## Linked from

- [render-box-broll-and-plates](../skill/render-box-broll-and-plates.md) (`skill:render-box-broll-and-plates`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Bodycam](../style/security-camera-footage--bodycam.md) (`style:security-camera-footage/bodycam`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg crop filter](https://ffmpeg.org/ffmpeg-filters.html#crop) · Reviewed 2026-12-14 · video.stabilize measures each frame's shift itself and moves the frame with crop, whose x and y accept a new value for each frame as a command.
  **Limit** · crop moves whole pixels and does not turn or zoom a frame, so the operation removes shake that is a shift; it does not remove rolling shutter or motion blur, and the edge fill is visible on large corrections.
