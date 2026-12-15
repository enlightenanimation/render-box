# blender.lineart_svg

Render Box operation · `op:blender.lineart_svg`

A scene's visible lines as vectors, out/lines.svg, from the scene camera of blend (a .blend with a camera) at frame (default the scene's current): Blender's own Line Art draws silhouettes, creases sharper than crease_deg (default 140,...

- Source: ops.py (OPS['blender.lineart_svg'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: blender.lineart_svg, 三维线稿导出矢量图

## Guidance

A scene's visible lines as vectors, out/lines.svg, from the scene camera of blend (a .blend with a camera) at frame (default the scene's current): Blender's own Line Art draws silhouettes, creases sharper than crease_deg (default 140, Blender's crease angle), material borders and intersections with hidden lines removed, bakes them into Grease Pencil and Blender's SVG exporter writes the paths. No extension is needed (the Freestyle SVG Exporter is not used). out/report.json gives the path count and the camera; NO_CAMERA, NO_MESHES and LINEART_EMPTY stop it under their names. For plotters, architectural line drawings and engraving looks; add tone with image.hatch or image.streamlines on a render of the same frame. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a 3D scene's visible lines as SVG. Not for tracing a raster picture: use svg.trace.

## Choice

- Best for: a 3D scene's visible lines as SVG
- Not for: tracing a raster picture
- Instead: `svg.trace`
- Costs: cpu on cpu, start 45.0 s, 30 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['blender.lineart_svg'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, the scene read, a Line Art bake of one frame and the SVG export; not yet measured
- Evidence (limits, row): ops.py OPS['blender.lineart_svg'] params and guidance
- Evidence (instead, row): ops.py OPS['svg.trace'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row blender.lineart_svg: its guidance names Blender

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender manual: Line Art modifier](https://docs.blender.org/manual/en/latest/grease_pencil/modifiers/generate/line_art.html) · Reviewed 2026-12-14 · blender.lineart_svg adds a scene Line Art object, bakes it and exports the Grease Pencil strokes as SVG.
  **Limit** · Not yet run in the image's Blender; operator names are taken from the documented API.
