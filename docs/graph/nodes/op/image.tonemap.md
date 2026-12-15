# image.tonemap

Render Box operation · `op:image.tonemap`

Turns scene-linear EXR frames (blender.render with format OPEN_EXR, Rec.709 primaries) into sRGB pictures through Tony McMapface (Tomasz Stachowiak, MIT or Apache-2.0), a display transform that compresses bright light like Reinhard...

- Source: ops.py (OPS['image.tonemap'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: display transform, image.tonemap, tone mapping, 色调映射
- 'tone mapping' also names, in rank order: `method:fix-a-three-js-pbr-look-by-environment-colour-space-tone-map-exposure`

## Guidance

Turns scene-linear EXR frames (blender.render with format OPEN_EXR, Rec.709 primaries) into sRGB pictures through Tony McMapface (Tomasz Stachowiak, MIT or Apache-2.0), a display transform that compresses bright light like Reinhard while keeping hues, desaturating only where a colour would clip, without adding contrast or saturation. frames are 1 to 600 .exr inputs in order; exposure (stops, default 0) scales the light first; bits 8 (default) or 16. The publisher's 48-a-side LUT is sampled exactly as its shader does (x / (x + 1), texel centres, trilinear), then the sRGB curve. Alpha is kept. Writes out/frames/frame_NNNN.png and out/tonemap.json (each frame's scene peak luminance and the share of pixels at full white). Best for photoreal or stylised 3D renders whose highlights (sun, emissive parts, neon) must roll off without hue shifts, rendered linear and finished outside Blender. Not for frames already in sRGB (PNG, video): grade those with video.grade; not for an ACES pipeline: use color.ocio_lut. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for scene-linear EXR frames turned into display pictures. Not for grading finished video: use video.grade.

## Choice

- Best for: scene-linear EXR frames turned into display pictures
- Not for: grading finished video
- Instead: `video.grade`
- Costs: cpu on cpu, start 45.0 s, 0.3 s per image (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['image.tonemap'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['image.tonemap'] params and guidance
- Evidence (instead, row): ops.py OPS['video.grade'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row image.tonemap: its guidance names Blender

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [tony-mc-mapface](../tool/tony-mc-mapface.md) (`tool:tony-mc-mapface`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Tony McMapface README](https://github.com/h3r2tic/tony-mc-mapface) · Reviewed 2026-12-14 · image.tonemap: neutral LUT display transform; hue preservation; no tweakables; MIT or Apache
  **Limit** · No controls: change the look before or after it.
- [Black is not black anymore?](https://github.com/h3r2tic/tony-mc-mapface/issues/6) · Reviewed 2026-12-14 · image.tonemap: blacks skewed to dark grey through quantisation
  **Limit** · No controls: change the look before or after it.
- [Add comparisons with popular tonemappers](https://github.com/h3r2tic/tony-mc-mapface/issues/3) · Reviewed 2026-12-14 · image.tonemap: users asking for comparisons
  **Limit** · No controls: change the look before or after it.
