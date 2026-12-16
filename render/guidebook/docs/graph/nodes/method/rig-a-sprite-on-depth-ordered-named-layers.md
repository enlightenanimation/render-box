# Rig a sprite on depth-ordered named layers

Method · `method:rig-a-sprite-on-depth-ordered-named-layers`

Split a character onto named layers ordered back to front (shadow, far leg, far arm, torso, head, near leg, near arm) so animation moves cels instead of redrawing pixels.

- Source: https://github.com/with-pebbly/aseprite-ai-artist/blob/cd1bd2fa812b7bd2bdfb02c90462d986a33745f8/skills/rig/SKILL.md
- First published 2026-09-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/with-pebbly/aseprite-ai-artist)
- Also called: cel animation layers, sprite rig
- 'sprite rig' also names, in rank order: `method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer`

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

- part of [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`): method:rig-a-sprite-on-depth-ordered-named-layers provenance names 'with pebbly aseprite ai artist'
- uses [Aseprite](../tool/aseprite.md) (`tool:aseprite`): method:rig-a-sprite-on-depth-ordered-named-layers provenance names 'aseprite'

## Linked from

- [Rig a 2D character from one illustration via layer split](rig-a-2d-character-from-one-illustration-via-layer-split.md) (`method:rig-a-2d-character-from-one-illustration-via-layer-split`) alternative to this
