# kit.isometric

Render Box operation · `op:kit.isometric`

Builds a modular building kit on a square grid and draws every piece from the same camera at one fixed scale.

- Source: ops.py (OPS['kit.isometric'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: kit.isometric, 等距视角素材套件

## Guidance

Builds a modular building kit on a square grid and draws every piece from the same camera at one fixed scale. The pieces are floor, wall, wall_door, wall_window, corner, roof (a gable) and stairs, each made on one tile of unit metres (default 2) with its corner at the origin, so pieces snap together on the grid; walls stand on the tile's back edge, 0.1 of a unit thick, wall_height metres tall (default 2.5). Each piece is drawn alone by an orthographic camera aimed at its tile's centre on the floor, at ppm pixels a metre (default 64), from projection isometric (default), dimetric (2:1) or top, so the tile's centre lands on the same pixel of every cell (anchor_px). Writes out/kit.blend and out/kit.glb (the seven pieces as objects), out/cells/<piece>_a<turn>_f<frame>.png, out/sheet.png (one row a piece) and out/report.json (render.sprite_sheet.v1; the floor's drawn width is checked against its diagonal at ppm). Fails SPRITE_SCALE when it misses by more than 2 pixels. Not yet run on a hosted machine. Restyle the pieces in blender.render from the kept .blend; the sheet is grey-box art. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for modular isometric building kits. Not for single model sprites: use model.sprite_sheet.

## Choice

- Best for: modular isometric building kits
- Not for: single model sprites
- Instead: `model.sprite_sheet`
- Costs: cpu on cpu, start 45.0 s, 15 s per call (estimate)
- Limits: wall 1200 s
- Evidence (best_for, row): ops.py OPS['kit.isometric'] guidance
- Evidence (costs, estimate): design estimate: seven small meshes built in Python, a GLB and seven Cycles CPU pictures at 16 samples; not yet measured
- Evidence (limits, row): ops.py OPS['kit.isometric'] params and guidance
- Evidence (instead, row): ops.py OPS['model.sprite_sheet'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): ops.py row kit.isometric: writes out/kit.glb
- uses [PNG](../format/png.md) (`format:png`): ops.py row kit.isometric: writes out/sheet.png

## Linked from

- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Wikipedia: Isometric projection](https://en.wikipedia.org/wiki/Isometric_projection) · Reviewed 2026-12-14 · kit.isometric's isometric camera looks down arctan(1/sqrt 2), 35.264 degrees, turned 45 degrees, so the three axes are drawn equally foreshortened.
  **Limit** · True isometric (35.264 degrees down) is not the 2:1 pixel-art projection most games call isometric; that one is offered as dimetric (30 degrees down).
