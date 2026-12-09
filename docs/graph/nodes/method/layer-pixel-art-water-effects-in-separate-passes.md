# Layer pixel-art water effects in separate passes

Method · `method:layer-pixel-art-water-effects-in-separate-passes`

Build pixel-art water from separate layers (depth tint, reflections, ripples, shoreline foam, highlights, motion) so each can be tuned and checked on its own.

- Status: proposed
- Also called: pixel water, pond reflection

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

post:2122714537824825660 (Kimo pond comparison)

## Linked from

- [Clean a concept into a shader-ready background plate](clean-a-concept-into-a-shader-ready-background-plate.md) (`method:clean-a-concept-into-a-shader-ready-background-plate`) uses this
- [Pixel-art pond water layering](../project/pixel-art-pond-water-layering.md) (`project:pixel-art-pond-water-layering`) implements this
