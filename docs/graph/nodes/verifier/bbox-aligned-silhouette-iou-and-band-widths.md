# Bounding-box aligned silhouette IoU and band widths

Verifier · `verifier:bbox-aligned-silhouette-iou-and-band-widths`

Builds a compare sheet of reference and clay render, aligns the two masks by bounding box, and reports IoU, aspect ratio and width at ten height bands; working targets about 0.85 IoU and band widths within 5 percent.

- Source: https://github.com/majidmanzarpour/blender-game-skills (blender-image-to-3d/scripts/compose_review.py)
- Also called: compare sheet, proportion check

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`)
- requires [pillow](../tool/pillow.md) (`tool:pillow`)
- verifies [PNG](../format/png.md) (`format:png`)
- verifies [Pick a code modelling construction per part](../method/pick-a-code-modelling-construction-per-part.md) (`method:pick-a-code-modelling-construction-per-part`)
