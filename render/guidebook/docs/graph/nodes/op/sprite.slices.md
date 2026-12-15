# sprite.slices

Render Box operation · `op:sprite.slices`

Sprite-stack slices from a MagicaVoxel .vox model (its first model and its palette, up to 256 voxels a side): one picture per height, bottom first, side by side on out/slices.png, the strip a sprite-stacking renderer draws upward one...

- Source: ops.py (OPS['sprite.slices'])
- Status: offered
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: sprite.slices, 九宫格切片

## Guidance

Sprite-stack slices from a MagicaVoxel .vox model (its first model and its palette, up to 256 voxels a side): one picture per height, bottom first, side by side on out/slices.png, the strip a sprite-stacking renderer draws upward one pixel a layer. scale (default 1) makes each voxel that many pixels, nearest only. out/preview.png stacks the slices turned by angle (default 30 degrees) and spacing pixels apart (default the scale) to show the look. Every voxel is counted back out of the slices before anything is written; out/slices.json gives the model's size, the slice size and the order. A .vox saved with no palette chunk is refused: save it again from MagicaVoxel. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for sprite-stack slices from a .vox model. Not for tile maps: use sprite.tilemap.

## Choice

- Best for: sprite-stack slices from a .vox model
- Not for: tile maps
- Instead: `sprite.tilemap`
- Costs: cpu on cpu, start 45.0 s, 0.5 s per call (estimate)
- Limits: vox model (its first model and its palette, up to 256 voxels a side); vox saved with no palette chunk is refused; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['sprite.slices'] guidance
- Evidence (costs, estimate): design estimate, not a live call: one picture per height of the model
- Evidence (limits, row): ops.py OPS['sprite.slices'] params and guidance
- Evidence (instead, row): ops.py OPS['sprite.tilemap'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sprite.slices: writes out/slices.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row sprite.slices: writes out/slices.png

## Linked from

- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MagicaVoxel file format (ephtracy/voxel-model)](https://github.com/ephtracy/voxel-model/blob/master/MagicaVoxel-file-format-vox.txt) · Reviewed 2026-12-14 · sprite.slices reads the SIZE, XYZI and RGBA chunks of a .vox file and writes one slice a height for sprite stacking.
  **Limit** · Only the first model of a file is read; scene graph transforms and materials are ignored.
