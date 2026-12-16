# Pose pixel-art parts on a 2D bone rig with an owner map

Method · `method:pose-pixel-art-parts-on-a-2d-bone-rig-with-an-owner-map`

Bind separately drawn transparent parts to named bones with parent, start, end and draw order, check pixel ownership in an owner map, then pose by local rotations or two-bone IK and export frames.

- Source: https://github.com/tolgrim-arch/pixelai-tools/blob/a7d04dde88a670976a82caa29f38b5df34bcbe4d/skills/pixelai-articulated-rig/SKILL.md
- First published 2026-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tolgrim-arch/PixelAI-Tools)
- Also called: 2d skeletal sprite, bone rig pixel art, cutout animation, owner map
- 'cutout animation' also names, in rank order: `style:2d-cut-out-and-rigged-puppet`

## When to use

A side-view or RPG character needs readable limbs, held tools or attack poses across many frames.

## Decide

Use part PNGs bound to bones for articulated actions; fall back to nearest-bone ownership from one PNG only for simple assets, overriding with paint polygons.

## Inputs

Part PNGs; bone list (parent, start, end, z); poses as radians, translations or IK targets.

## Method

Draw each part on its own transparent layer. Define bones and their draw order. Render the owner map and check every pixel belongs to the right bone. Write poses per frame; use IK for feet and hands. Export a PNG, GIF, contact sheet or game sheet and run the animation checks on it.

## Expected artifact

Posed frames and a sprite sheet with consistent parts.

## Check

Owner map has no pixels on the wrong bone; feet stay planted where declared; held tools stay attached.

## Failure clue

Rotated pixel art smearing because parts were not drawn separately; wrong z order at a swing.

## Provenance

Tolgrim-arch/PixelAI-Tools skills/pixelai-articulated-rig/SKILL.md @a7d04dde

## Links

- part of [pixelai-tools](../repo/tolgrim-arch--pixelai-tools.md) (`repo:tolgrim-arch/pixelai-tools`): method:pose-pixel-art-parts-on-a-2d-bone-rig-with-an-owner-map provenance names 'tolgrim arch pixelai tools'
- uses [GIF](../format/gif.md) (`format:gif`): method:pose-pixel-art-parts-on-a-2d-bone-rig-with-an-owner-map method names 'gif'
- uses [PNG](../format/png.md) (`format:png`): method:pose-pixel-art-parts-on-a-2d-bone-rig-with-an-owner-map decision names 'png'
