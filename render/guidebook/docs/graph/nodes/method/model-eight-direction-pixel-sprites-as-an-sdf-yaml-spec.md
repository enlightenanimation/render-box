# Model eight-direction pixel sprites as an SDF YAML spec

Method · `method:model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec`

Describe a character as one YAML spec (skeleton, SDF parts, materials, palette, animations), render it as a 3D model to pixel art in 8 directions, and iterate with cheap pose previews before a full render.

- Source: https://github.com/LucasJRamos/spritekiln/blob/17ae0ea8d822b9bb543e539118516ae37d25b114/GEMINI.md
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/LucasJRamos/spritekiln)
- Also called: 8 direction sprite, procedural pixel art, sdf sprite, spritekiln, top-down sprite
- '8 direction sprite' also names, in rank order: `method:rig-2-5d-characters-with-ik-gaits-and-grip-checks-in-eight-facings`, `method:turn-one-sdf-model-into-consistent-multi-direction-pixel-sprites`, `method:complete-a-sprite-direction-by-masked-side-panel-inpainting`
- 'procedural pixel art' also names, in rank order: `method:compile-pixel-art-worlds-from-measured-tables-not-drawn-pixels`
- 'spritekiln' also names, in rank order: `repo:lucasjramos/spritekiln`

## When to use

A game needs a character, monster or prop as animated pixel art in several directions.

## Decide

Record the project art style once (view, height, palette rules) before any asset; edit one part or key at a time.

## Inputs

Brief, recorded style, optional splash art, base template or kits.

## Method

Interview and record the style; create the spec from a template; validate after every edit; preview with draft poses for silhouettes, close-ups for faces and change diffs; render all directions and clips only at the end; have a read-only director review sheets and QA output; export to the engine.

## Expected artifact

Atlas PNG, JSON metadata, GIFs and QA report.

## Check

Validation clean; full pose in all directions reviewed; QA report and director review addressed.

## Failure clue

Judging quality on draft renders; thin parts breaking; editing base templates instead of overriding keys.

## Provenance

LucasJRamos/spritekiln .claude/skills/spritekiln/SKILL.md, SPEC.md, workflow.md, .claude/agents/

## Links

- alternative to [Draw indexed pixel sprites in silhouette, flats, details stages](draw-indexed-pixel-sprites-in-silhouette-flats-details-stages.md) (`method:draw-indexed-pixel-sprites-in-silhouette-flats-details-stages`): a 3D SDF model gives coherent rotations instead of hand-drawing each direction
- part of [SpriteKiln](../repo/lucasjramos--spritekiln.md) (`repo:lucasjramos/spritekiln`): method:model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec provenance names 'lucasjramos spritekiln'
- uses [PNG](../format/png.md) (`format:png`): method:model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec expected_artifact names 'png'

## Linked from

- [Camera-corrected silhouette IoU against concept art](../verifier/camera-corrected-silhouette-iou-against-concept-art.md) (`verifier:camera-corrected-silhouette-iou-against-concept-art`) verifies this
- [SpriteKiln golden renders and engine import checks](../verifier/spritekiln-golden-renders-and-engine-import-checks.md) (`verifier:spritekiln-golden-renders-and-engine-import-checks`) verifies this
