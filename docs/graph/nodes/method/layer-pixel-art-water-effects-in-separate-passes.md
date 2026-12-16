# Layer pixel-art water effects in separate passes

Method · `method:layer-pixel-art-water-effects-in-separate-passes`

Build pixel-art water from separate layers (depth tint, reflections, ripples, shoreline foam, highlights, motion) so each can be tuned and checked on its own.

- Source: https://github.com/winkidney/pixel-art-water-vfx-demo/blob/ed07ad1e7790f2e3aa8f3b13c212928d58d64321/docs/water-vfx-design.md
- Status: proposed
- First published 2026-11-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/winkidney/pixel-art-water-vfx-demo)
- Also called: pixel water, pond reflection
- 'pixel water' also names, in rank order: `repo:madmanbros/godot-pixel-beach-water`

## When to use

A pixel scene has water that reads as a flat texture.

## Decide

Add effects as independent layers rather than repainting one texture.

## Inputs

Pixel scene with a water mask.

## Method

Tint by depth; add a flipped, distorted reflection; animate ripple lines; foam at the shore; sparse highlights; composite in order on the same palette.

## Expected artifact

Animated pixel water layer stack.

## Check

Each layer toggles independently; palette count unchanged; loop is seamless.

## Failure clue

Reflection breaks the pixel grid when distortion is sub-pixel.

## Provenance

saved reference (Kimo pond comparison)

## Links

- part of [pixel-art-water-vfx-demo](../repo/winkidney--pixel-art-water-vfx-demo.md) (`repo:winkidney/pixel-art-water-vfx-demo`): graph-locators.json: definition read in winkidney/pixel-art-water-vfx-demo at ed07ad1e7790f2e3aa8f3b13c212928d58d64321, docs/water-vfx-design.md

## Linked from

- [Pixel-art pond water layering](../project/pixel-art-pond-water-layering.md) (`project:pixel-art-pond-water-layering`) implements this
