# Compile pixel-art worlds from measured tables, not drawn pixels

Method · `method:compile-pixel-art-worlds-from-measured-tables-not-drawn-pixels`

Language models write tables, distributions, constraints and tests, never pixels: a world is plan rows, light-derived colour ramps, surface rows and species rows with cited authorities; sprites store materials, never colour, and a GPU compositor quantises to a scene palette.

- Source: https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/AGENTS.md
- First published 2026-11-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/trinity-works/frostwind)
- Also called: data-driven pixel art, derived sprites, frostwind, procedural pixel art, world compiler
- 'frostwind' also names, in rank order: `repo:trinity-works/frostwind`
- 'procedural pixel art' also names, in rank order: `method:model-eight-direction-pixel-sprites-as-an-sdf-yaml-spec`

## When to use

Generating a large pixel-art world or cast with an agent while keeping it consistent and checkable.

## Decide

Nothing drawn that can be derived, nothing chosen that can be measured, nothing claimed that cannot be checked.

## Inputs

Real measurements with sources (sizes in metres, reflectance, sun), one dimensional authority (player height in pixels per metre).

## Method

1) State the world as a plan row (terrain, water model, settlements). 2) Derive colour ramps from reflectance and the world's sun; never type RGB. 3) Add surface, species and character rows, each with a measured, derived or named-authored value. 4) Synthesise sprites from materials, normals and occlusion. 5) Place by affordance, composite in ordered passes, dither and snap to the palette. 6) Run the closest area test after each step.

## Expected artifact

An offline HTML world built from data rows, with tests per law.

## Check

Area tests (palette, lighting, gait, architecture) pass; a frame shot confirms the look.

## Failure clue

A table no drawing code reads, or a literal colour that bypasses the ramps.

## Provenance

https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/AGENTS.md ; https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/.claude/skills/add-world/SKILL.md ; https://github.com/trinity-works/frostwind/blob/537ed51d215096df54ab45770f4f811481a2986b/.claude/skills/add-character/SKILL.md

## Links

- alternative to [Author pixel sprites as text grids compiled to an atlas](author-pixel-sprites-as-text-grids-compiled-to-an-atlas.md) (`method:author-pixel-sprites-as-text-grids-compiled-to-an-atlas`): derives pixels from physical tables instead of authored grids
- part of [Frostwind](../repo/trinity-works--frostwind.md) (`repo:trinity-works/frostwind`): method:compile-pixel-art-worlds-from-measured-tables-not-drawn-pixels provenance names 'trinity works frostwind'

## Linked from

- [Same-seed frame pair pixel review with a three-candidate taste gate](../verifier/same-seed-frame-pair-pixel-review-with-three-candidate-taste-gate.md) (`verifier:same-seed-frame-pair-pixel-review-with-three-candidate-taste-gate`) verifies this
