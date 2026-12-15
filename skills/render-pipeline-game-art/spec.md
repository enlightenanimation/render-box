# Game-art stage 1: the art spec

The kind owns this stage: no studio stage writes an engine-facing spec.

**For.** One file of numbers every later stage is checked against by script. **Takes.** The game design: camera
(side, top-down, isometric), zoom and target screens, the engine and its import format.

**Makes.** The spec, as data:
- Grid: one pixel size (16, 32 or 48 px tiles) and the sprite canvas with its anchor point; the canvas keeps a 1 px
  clear border around the drawing so packed or flipbook cells do not bleed.
- Palette: a list of colours, saved as a swatch image, used by `image.palette_lock` in every later stage.
- Clips: each animation with its frame count and frame rate.
- Tiling: the scheme, 16 tiles from four neighbours or 47 from eight, and the engine's bitmask mode matching it.
- UI: each element, its states (normal, hover, pressed, disabled) and nine-slice border sizes.
- Delivery: atlas data format, tile map format, font format, padding.

**Check that ends it.** Every number set; the engineer confirms the formats load; the art director confirms grid and
palette.

**World holds.** The spec file and palette swatch as source.

**Usual failures.** Choosing the canvas size after drawing. A bitmask mode in the engine that differs from the drawn
case. A palette that grows sprite by sprite.

**Hosted.** Code first.

**Ask the index.** Which autotile scheme does Godot read? What canvas size suits a 16 px tile character?
