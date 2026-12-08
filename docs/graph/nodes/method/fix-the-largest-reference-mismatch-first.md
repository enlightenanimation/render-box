# Fix the largest mismatch with the reference before adding scope

Method · `method:fix-the-largest-reference-mismatch-first`

Build a minimal scene, render it beside the reference, fix the single biggest visual difference, and only expand assets and levels after the core look matches.

- Source: https://github.com/gokayfem/reference-to-game
- Also called: largest mismatch first, reference matching loop

## When to use

An agent must reproduce a reference look (image, video, sketch) in an engine scene or game.

## Decide

Iterate on the core scene against the reference before adding content; rank differences and fix the largest first.

## Inputs

Reference media; a minimal engine scene; a renderer that can match the reference camera.

## Method

Render the scene from the reference viewpoint; compare side by side or by metric; list differences by size (palette, silhouette, lighting, scale); fix the top one; re-render; repeat until the ranked list holds only small items; then add assets and levels.

## Expected artifact

A scene whose render matches the reference look, then an expanded game in the same look.

## Check

Side-by-side render and a perceptual or palette distance to the reference fall each round.

## Failure clue

Many assets added while the base palette or lighting still differs, so every asset must be redone.

## Provenance

https://github.com/gokayfem/reference-to-game; x.com post 2124805160673165671

## Links

- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`)

## Linked from

- [Build photoreal scenes from material systems, not hand-placed meshes](build-photoreal-scenes-from-material-systems-not-hand-placed-meshes.md) (`method:build-photoreal-scenes-from-material-systems-not-hand-placed-meshes`) uses this
- [reference-to-game](../repo/gokayfem--reference-to-game.md) (`repo:gokayfem/reference-to-game`) implements this
