# measure.grain

Render Box operation · `op:measure.grain`

Measures film grain and gate weave from footage (a clip, or a still for grain alone), to out/grain.json.

- Source: ops.py (OPS['measure.grain'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.grain, 胶片颗粒测量

## Guidance

Measures film grain and gate weave from footage (a clip, or a still for grain alone), to out/grain.json. FFmpeg reads up to frames grey frames (default 96) at up to 960 px wide. Grain is the frame less its own blur: its spread in 8-bit levels by quarter of the brightness range and overall (grain_std), and its size (grain_size_px, the lag where the grain stops matching itself). Gate weave is the frame-to-frame shift by FFT cross-correlation less its 9-frame average, so a pan is not weave: its spread in pixels, x and y (weave_rms_px), and the period of its strongest swing in frames. Match a render to a plate: set image.film_look's grain and grain_size so measure.grain on the render reads what it read on the plate, and shake the render by the weave with ffmpeg.run. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for film grain and gate weave in footage. Not for colour grade numbers: use measure.grade.

## Choice

- Best for: film grain and gate weave in footage
- Not for: colour grade numbers
- Instead: `measure.grade`
- Costs: cpu on cpu, start 45.0 s, 5 s per call (estimate)
- Limits: FFmpeg reads up to frames grey frames (default 96) at up to 960 px wide; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['measure.grain'] guidance
- Evidence (costs, estimate): design estimate, not a live call: FFmpeg decodes about a hundred grey frames and numpy measures them
- Evidence (limits, row): ops.py OPS['measure.grain'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.grade'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.grain: writes out/grain.json
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row measure.grain: its guidance names ffmpeg

## Linked from

- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Foroosh, Zerubia and Berthod, Extension of phase correlation to subpixel registration (IEEE TIP 2002)](https://doi.org/10.1109/83.988953) · Reviewed 2026-12-14 · measure.grain finds frame-to-frame gate weave by FFT cross-correlation, a half-whitened form of phase correlation, with a sub-pixel peak.
  **Limit** · Weave is read as whole-frame translation; rotation and breathing are not measured. Grain size is an autocorrelation half-width, not a stock's RMS granularity.
