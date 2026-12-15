# Render sprite-stack scenes with instanced slices and a G-buffer

Method · `method:render-sprite-stack-scenes-with-instanced-slices-and-a-gbuffer`

Draw many sprite stacks with any camera in WebGL2: one instanced draw of slice quads, thickness fill with an edge-on guard, height-sorted order with front-to-back hidden-surface removal, a G-buffer with deferred lighting, and an exact overdraw count.

- Source: https://github.com/loktar00/sprite-stack-engine/blob/ddcccccfe6779c8433773279fe86da39e5d1d0d3/skills/sprite-stack-engine/SKILL.md
- First published 2026-11-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/loktar00/sprite-stack-engine)
- Also called: overdraw, pseudo 3d pixel art, sprite stacking engine

## When to use

A sprite-stacked scene must rotate, tilt or zoom, has gaps between slices, or is fill-rate bound.

## Decide

Measure overdraw with a count pass rather than estimating.

## Inputs

Slice atlases, scene layout, camera.

## Method

Instance one quad per slice; fill thickness between slices and guard edge-on views; sort by height and draw front to back with depth rejection; write palette index and normal to a G-buffer; light in a deferred pass with height-map shadows; render at an internal resolution; run the overdraw counter.

## Expected artifact

A lit stacked scene and an overdraw figure.

## Check

Overdraw near one fragment per pixel; no gaps at steep tilt.

## Failure clue

Slices separating at grazing angles; fill cost growing with stack height.

## Provenance

loktar00/sprite-stack-engine skills/sprite-stack-engine/SKILL.md

## Links

- alternative to [Render pseudo-3D objects by sprite stacking](render-pseudo-3d-objects-by-sprite-stacking.md) (`method:render-pseudo-3d-objects-by-sprite-stacking`): scene-scale pipeline with lighting and measured overdraw
- part of [sprite-stack-engine](../repo/loktar00--sprite-stack-engine.md) (`repo:loktar00/sprite-stack-engine`): method:render-sprite-stack-scenes-with-instanced-slices-and-a-gbuffer provenance names 'loktar00 sprite stack engine'
