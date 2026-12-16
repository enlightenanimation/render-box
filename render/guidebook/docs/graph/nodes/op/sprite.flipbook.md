# sprite.flipbook

Render Box operation · `op:sprite.flipbook`

Lays 2 to 256 frames of one size on one grid sheet, out/flipbook.png, in the order given, row by row from the top left, with out/flipbook.json: the cell size, columns (default the square root of the count, rounded up), rows, frames and...

- Source: ops.py (OPS['sprite.flipbook'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: sprite.flipbook, 逐帧拼图表

## Guidance

Lays 2 to 256 frames of one size on one grid sheet, out/flipbook.png, in the order given, row by row from the top left, with out/flipbook.json: the cell size, columns (default the square root of the count, rounded up), rows, frames and fps, which a Godot or Unity flipbook material reads. It measures what a flipbook fails on. cell_bleed names the frames with colour in the outer border px of the cell (default 1), which an engine's filter smears into the next cell. For a loop (the default) seam compares the change from the last frame to the first with the typical change between neighbours: over max_seam times it (default 1.5) the loop pops, and a last frame equal to the first holds a frame (a hitch). With loop false, empty_ends says whether the first and last frames are empty. Every cell is read back out of the sheet before anything is written. For sprites of different sizes or trimmed frames use sprite.pack. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for frames of one size on a grid sheet. Not for packed atlases: use sprite.pack.

## Choice

- Best for: frames of one size on a grid sheet
- Not for: packed atlases
- Instead: `sprite.pack`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: Lays 2 to 256 frames of one size on one grid sheet, out/flipbook; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['sprite.flipbook'] guidance
- Evidence (costs, estimate): design estimate, not a live call: Pillow decodes and pastes each frame
- Evidence (limits, row): ops.py OPS['sprite.flipbook'] params and guidance
- Evidence (instead, row): ops.py OPS['sprite.pack'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sprite.flipbook: writes out/flipbook.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row sprite.flipbook: writes out/flipbook.png
- uses [godot](../tool/godot.md) (`tool:godot`): ops.py row sprite.flipbook: its guidance names godot

## Linked from

- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Godot CanvasItemMaterial particle animation frames](https://docs.godotengine.org/en/stable/classes/class_canvasitemmaterial.html) · Reviewed 2026-12-13 · sprite.flipbook writes a grid sheet with its columns and rows, which a flipbook material reads as horizontal and vertical frame counts.
  **Limit** · The sheet is laid out, not played: cell bleed and the loop seam are measured on pixels, and how an engine filters or mip-maps the sheet is the engine's setting.
