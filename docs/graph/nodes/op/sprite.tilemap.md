# sprite.tilemap

Render Box operation · `op:sprite.tilemap`

A tile map in Tiled's JSON map layout (out/map.tmj, format 1.10, its tileset embedded), which Tiled, Godot's and Phaser's Tiled importers and LDtk's importer read, with the tiles laid on one grid, out/tileset.png, and a drawn...

- Source: ops.py (OPS['sprite.tilemap'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: sprite.tilemap, 瓦片地图拼接

## Guidance

A tile map in Tiled's JSON map layout (out/map.tmj, format 1.10, its tileset embedded), which Tiled, Godot's and Phaser's Tiled importers and LDtk's importer read, with the tiles laid on one grid, out/tileset.png, and a drawn out/preview.png. tiles lists 1 to 1024 tile pictures of one size, in tile-id order. map is a .json input: {legend: {character: tile picture}, layers: [{name, rows: [text, ...]}], orientation?, cell?: [w, h]}; '.' or a space is an empty cell. orientation orthogonal (default) or isometric (a diamond grid whose cell defaults to the tile's width and half of it); a tile taller than its cell stands on the cell's bottom edge, as Tiled draws it. A character the legend lacks, or a legend entry that names no tile, fails the call with where it is. out/tilemap.json gives the cells, the tiles placed and the tiles never used. Make the tiles with sprite.pack's frames or image.pixel_clean first; this writes the map, not the art. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for Tiled JSON tile maps. Not for sprite atlases: use sprite.pack.

## Choice

- Best for: Tiled JSON tile maps
- Not for: sprite atlases
- Instead: `sprite.pack`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per call (estimate)
- Limits: tiles lists 1 to 1024 tile pictures of one size, in tile-id order; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['sprite.tilemap'] guidance
- Evidence (costs, estimate): design estimate, not a live call: Pillow lays the tiles and draws the preview
- Evidence (limits, row): ops.py OPS['sprite.tilemap'] params and guidance
- Evidence (instead, row): ops.py OPS['sprite.pack'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sprite.tilemap: writes out/tilemap.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row sprite.tilemap: writes out/tileset.png
- uses [godot](../tool/godot.md) (`tool:godot`): ops.py row sprite.tilemap: its guidance names godot

## Linked from

- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Tiled documentation: JSON map format](https://doc.mapeditor.org/en/stable/reference/json-map-format/) · Reviewed 2026-12-14 · sprite.tilemap writes Tiled's JSON map with an embedded tileset, tile layers as lists of global ids, orthogonal or isometric.
  **Limit** · Tile layers only: no object layers, flips, animated tiles or staggered and hexagonal maps. Open the map in Tiled or the target engine's importer to check it.
