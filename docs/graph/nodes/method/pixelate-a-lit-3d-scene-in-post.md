# Make pixel art from a lit 3D scene

Method · `method:pixelate-a-lit-3d-scene-in-post`

Model and light the scene or creature in 3D, render at low resolution with nearest sampling and a fixed palette, so pixel art keeps real depth, turns and lighting without hand-drawn frames.

- Source: https://github.com/JacobKulberg/fish-gen/blob/0faa79003ca50a7d422b618cb59179d9834094f1/README.md
- First published 2026-10-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/JacobKulberg/fish-gen)
- Also called: 3d to pixel art, pixel post process, pixelated 3d
- '3d to pixel art' also names, in rank order: `style:pixel-art/3d-rendered-to-pixels`
- 'pixelated 3d' also names, in rank order: `style:pixel-art/3d-rendered-to-pixels`

## When to use

A 2D pixel look is wanted but views, turns or weather must stay consistent across many frames.

## Decide

Author in 3D and quantise in post instead of generating or painting each sprite.

## Inputs

3D scene or procedural model (seeded), lights, target pixel grid size, palette.

## Method

1. Build the subject in 3D from a seed or YAML. 2. Light it. 3. Render to the target grid with nearest-neighbour downscale. 4. Map colours to the fixed palette, optional ordered dither. 5. Export frames as a sheet with JSON metadata.

## Expected artifact

Pixel sprite sheet or pixel-styled scene frames with consistent palette and grid.

## Check

Every pixel lies on the target grid and every colour is in the palette; turns show no sprite flip artefacts.

## Failure clue

Shimmering edges when the camera moves: snap camera to whole texels.

## Provenance

saved reference; repo:jacobkulberg/fish-gen; repo:lucasjramos/spritekiln

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): read in austinz21/cinematic-skills at 0e5b3fe57574: skills/still-to-film/examples/blender/mothership.py names 'blender'
- uses [three](../tool/three.md) (`tool:three`): read in blendi-remade/dioramas at 868539fb5b64: examples/abyssal/beams.js names 'three'

## Linked from

- [fish-gen](../repo/jacobkulberg--fish-gen.md) (`repo:jacobkulberg/fish-gen`) implements this
- [SpriteKiln](../repo/lucasjramos--spritekiln.md) (`repo:lucasjramos/spritekiln`) implements this
