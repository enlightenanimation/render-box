# Render a large poster as exact tiles under one camera

Method · `method:render-a-large-poster-as-exact-tiles-under-one-camera`

Split a very large path-traced plate into non-overlapping tiles that share one global camera and pixel grid, so tiles join without feathering, and feed thematic colour as an aligned RGBA raster rather than a post-render overlay.

- Source: https://github.com/milos-agathon/forge3d/blob/HEAD/.claude/skills/map-maker/references/recipes.md
- Also called: large plate rendering, poster render tiles, terrain poster, tiled render

## When to use

A final image is too large to render in one GPU pass (e.g. 4096 px or more path-traced terrain).

## Decide

Tile in the renderer's own pixel coordinates with one camera (pinhole, off-axis or orthographic); use nearest sampling for categorical rasters, bilinear for continuous.

## Inputs

Scene and camera, target size, tile size, optional thematic RGBA raster aligned to the terrain grid.

## Method

Fix the global camera and output grid. Render each tile as an exact sub-rectangle of that grid with the same sampling seed policy. Pass thematic colour into the material as an albedo map so lighting and the render certificate describe the final pixels. Assemble tiles by placement only.

## Expected artifact

One large plate assembled from tiles, plus its certificate.

## Check

Pixel rows across tile borders show no seam or duplicated pixels; a downscaled tiled render matches a small single-pass render.

## Failure clue

Overlap blending needed (camera or jitter differs per tile) or colours tinted after lighting.

## Provenance

milos-agathon/forge3d .claude/skills/map-maker/references/recipes.md

## Links

- alternative to [Anchor each upscale tile to its own conditioning](anchor-each-upscale-tile-to-its-own-conditioning.md) (`method:anchor-each-upscale-tile-to-its-own-conditioning`): deterministic renderer tiling instead of generative tile upscaling
- part of [forge3d](../repo/milos-agathon--forge3d.md) (`repo:milos-agathon/forge3d`)
