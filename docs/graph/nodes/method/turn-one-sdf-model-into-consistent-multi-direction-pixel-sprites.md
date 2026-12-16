# Turn one SDF model into consistent multi-direction pixel sprites

Method · `method:turn-one-sdf-model-into-consistent-multi-direction-pixel-sprites`

Model an organic creature or prop once as a 3D signed distance field of capsules, ellipsoids and boxes, then project, shade with discrete ramps and outline it for 4, 8 or 16 directions and animate it.

- Source: https://github.com/tolgrim-arch/pixelai-tools/blob/a7d04dde88a670976a82caa29f38b5df34bcbe4d/skills/pixelai-sdf-3d/SKILL.md
- First published 2026-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tolgrim-arch/PixelAI-Tools)
- Also called: 8 direction sprite, SDF sprites, pixel art from 3d, turnaround
- '8 direction sprite' also names, in rank order: `method:model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec`, `method:rig-2-5d-characters-with-ik-gaits-and-grip-checks-in-eight-facings`, `method:complete-a-sprite-direction-by-masked-side-panel-inpainting`
- 'turnaround' also names, in rank order: `skill:render-box-character-showcase-and-turnaround`, `repo:ukr8b3g-cmyk/h3-character-sheet-designer`

## When to use

Hand-drawn 8- or 16-direction turnarounds drift in silhouette and volume.

## Decide

Draw the subject once in 3D and let projection keep volume and lighting consistent across directions.

## Inputs

SDF JSON (axes: +z forward, +y up); palette ramp; direction count; animation keys.

## Method

Combine tapered capsules, ellipsoids and boxes into the model. Render each yaw at the native size with hue-shifted discrete ramps and a 1px external outline. Animate by moving primitives per frame (idle, fly, swim). Review a contact sheet of all directions together.

## Expected artifact

A multi-direction sprite sheet with consistent silhouette.

## Check

Silhouette size and light direction stay consistent across directions on the contact sheet.

## Failure clue

Primitives too thin to survive downsampling; light that rotates with the model.

## Provenance

Tolgrim-arch/PixelAI-Tools skills/pixelai-sdf-3d/SKILL.md @a7d04dde

## Links

- part of [pixelai-tools](../repo/tolgrim-arch--pixelai-tools.md) (`repo:tolgrim-arch/pixelai-tools`): method:turn-one-sdf-model-into-consistent-multi-direction-pixel-sprites provenance names 'tolgrim arch pixelai tools'
- uses [PNG](../format/png.md) (`format:png`): read in tolgrim-arch/pixelai-tools at a7d04dde88a6: skills/pixelai-sdf-3d/SKILL.md names 'png'
