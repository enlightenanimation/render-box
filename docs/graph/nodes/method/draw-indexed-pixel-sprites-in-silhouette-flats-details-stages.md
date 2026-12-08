# Draw indexed pixel sprites in silhouette, flats, details stages

Method · `method:draw-indexed-pixel-sprites-in-silhouette-flats-details-stages`

An agent paints a pixel character through a palette-index CLI in three stages, blocking a one-colour silhouette, then colour flats, then details, previewing scaled output and an ASCII grid after each stage and using rectangle fills instead of single pixels.

- Also called: agent pixel art, indexed palette sprite, pixelforge draw

## When to use

A coding agent must author or fix pixel sprites that a person will also edit.

## Decide

Cells hold palette indices only; reuse poses by duplicating and editing the difference; batch requests and merge adjacent same-colour rectangles.

## Inputs

Canvas size, palette, character brief.

## Method

Pick canvas (e.g. 96 or 128 for game sprites); block silhouette; preview; lay flats; preview; add details (eyes, teeth, damage); preview with scale and ASCII; for animation duplicate a pose and edit only changed pixels.

## Expected artifact

An indexed sprite project exportable to PNG sheets.

## Check

Preview after each stage reads clearly; a separate read-only critique lists defects.

## Failure clue

Single-pixel stamping of flat areas; invented RGB outside the palette; stage completion mistaken for finished art.

## Provenance

pixelforge-ai skills/pixelforge-draw and skills/pixelforge

## Links

- part of [PixelForge](../repo/starcloud530--pixelforge-ai.md) (`repo:starcloud530/pixelforge-ai`)
- uses [PNG](../format/png.md) (`format:png`)

## Linked from

- [Model eight-direction pixel sprites as an SDF YAML spec](model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec.md) (`method:model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec`) alternative to this
- [Read-only pixel sprite critique that must list defects](../verifier/read-only-pixel-sprite-critique.md) (`verifier:read-only-pixel-sprite-critique`) verifies this
