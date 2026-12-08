# Rig a sprite on depth-ordered named layers

Method · `method:rig-a-sprite-on-depth-ordered-named-layers`

Split a character onto named layers ordered back to front (shadow, far leg, far arm, torso, head, near leg, near arm) so animation moves cels instead of redrawing pixels.

- Also called: cel animation layers, sprite rig

## When to use

Before animating, or when limbs are baked into one layer.

## Decide

Rig first; build split rather than separating later; keep names stable and unique per group path.

## Inputs

Sprite or brief.

## Method

Create rig layers in one batch; draw each part on its own layer; to split an existing sprite, read exact boundaries from the ascii view and move parts per layer; address duplicate names by group path.

## Expected artifact

Named layer stack ready for cel animation.

## Check

Each layer holds only its part; far arm partly hidden by torso.

## Failure clue

Clipped limbs from guessed coordinates; ambiguous same-named layers.

## Provenance

github.com/with-pebbly/aseprite-ai-artist skills/rig

## Links

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`)
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`)

## Linked from

- [Build a layered 2D avatar from one image by generated part redraws](build-a-layered-2d-avatar-from-one-image-by-generated-part-redraws.md) (`method:build-a-layered-2d-avatar-from-one-image-by-generated-part-redraws`) uses this
- [Rig a 2D character from one illustration via layer split](rig-a-2d-character-from-one-illustration-via-layer-split.md) (`method:rig-a-2d-character-from-one-illustration-via-layer-split`) alternative to this
