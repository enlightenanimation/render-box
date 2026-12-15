# Make sprite animation normal maps split at pose changes

Method · `method:make-sprite-animation-normal-maps-split-at-pose-changes`

Generate normal maps for sprite animations by sending frames as a GIF, splitting clips where the silhouette changes a lot (wind-up, strike, recover), and choosing the DirectX or OpenGL convention by engine.

- Source: https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-normal/SKILL.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/lexingel/pixellab-game-art)
- Also called: 2d lighting, normal map animation, sprite normal map
- 'sprite normal map' also names, in rank order: `repo:hugo-dz/spritefusion-sprite-normals`

## When to use

2D sprites must be lit by a game engine.

## Decide

Idles and walks can go whole; big pose changes get one call per segment.

## Inputs

Sprite or animation frames; target engine.

## Method

1) Pack frames as a GIF (a PNG strip is read as one image). 2) Split at large pose changes. 3) Generate a normal map per segment with the engine's convention. 4) Cut results back to frames and rebuild the sheet.

## Expected artifact

Per-frame normal maps aligned with the sprite sheet.

## Check

Light the sprite in the engine; look for bands on late frames.

## Failure clue

Horizontal banding on frames far from the first, a sign the clip needed splitting.

## Provenance

https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/claude-code/pga-normal/SKILL.md

## Links

- part of [pixellab-game-art](../repo/lexingel--pixellab-game-art.md) (`repo:lexingel/pixellab-game-art`): method:make-sprite-animation-normal-maps-split-at-pose-changes provenance names 'lexingel pixellab game art'
