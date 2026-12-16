# video.grade

Render Box operation · `op:video.grade`

Applies one grade to a clip from a file the call stages as an input: lut names a .cube 3D LUT (interp tetrahedral by default; nearest for a hard-step palette LUT), or curve names a Photoshop .acv curve.

- Source: ops.py (OPS['video.grade'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: video.grade, 视频调色

## Guidance

Applies one grade to a clip from a file the call stages as an input: lut names a .cube 3D LUT (interp tetrahedral by default; nearest for a hard-step palette LUT), or curve names a Photoshop .acv curve. Exactly one of them. strength (default 1) mixes the graded picture over the original, so 0.5 is a half-strength grade. The file's name holds only letters, digits, dot, dash, underscore and slash. Writes out/graded.mp4 (or the container named), sound kept. A LUT expects the colour space it was made for: say which in the shot notes, and compare before and after with measure.visual. video.grade_match makes a LUT from a reference; image.palette_lut makes one from a palette. This image's default video is H.264 (x264) with AAC in MP4. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for applying a LUT or curve to a clip. Not for finding the grade: use video.grade_match.

## Choice

- Best for: applying a LUT or curve to a clip
- Not for: finding the grade
- Instead: `video.grade_match`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['video.grade'] guidance
- Evidence (costs, estimate): design estimate, not a live call: a lut3d encode runs at about real time at 1080p
- Evidence (limits, row): ops.py OPS['video.grade'] params and guidance
- Evidence (instead, row): ops.py OPS['video.grade_match'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [dash](../tool/dash.md) (`tool:dash`): ops.py row video.grade: its guidance names dash

## Linked from

- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [FFmpeg curves filter](https://ffmpeg.org/ffmpeg-filters.html#curves) · Reviewed 2026-12-13 · video.grade applies a Photoshop .acv curve with the curves filter when curve is named, then mixes the graded picture over the original by strength.
  **Limit** · A curve file is applied in the clip's own colour space. Nothing checks that the curve was made for that space, and strength mixes pictures, not curve values.
