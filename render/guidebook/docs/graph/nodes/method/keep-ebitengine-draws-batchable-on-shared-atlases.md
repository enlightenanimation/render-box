# Keep Ebitengine draws batchable on shared atlases

Method · `method:keep-ebitengine-draws-batchable-on-shared-atlases`

Order draw calls so successive ones share destination, blend, filter, shader and uniforms; let the automatic atlas pack images; inspect the real GPU command list rather than counting Go draw calls.

- Source: https://github.com/hajimehoshi/ebiten/blob/35c627a775c9e92c6ed78a579e494e83fb03a9e0/skills/efficient-ebitengine-rendering/SKILL.md
- First published 2013-06-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/hajimehoshi/ebiten)
- Also called: draw call batching, ebitengine performance, texture atlas batching

## When to use

Many sprites or offscreen passes make a 2D renderer slow.

## Decide

Group compatible draws within painter's-order limits; leave images managed unless a measured issue justifies opting out.

## Inputs

The draw loop, the images and shaders it uses, a way to dump GPU commands.

## Method

Keep successive draws compatible: same destination, blend, filter, shader and uniform values. Position, rotation, scale and colour scale may differ freely. Avoid switching per-object shader uniforms; pass varying values as vertex data. Do not reorder overlapping translucent sprites. Inspect the emitted command list for the target version to confirm merges.

## Expected artifact

A frame with fewer GPU draw commands and the same image.

## Check

Dumped command count drops while the rendered frame matches the previous output pixel for pixel.

## Failure clue

Unmanaged images or per-object uniforms quietly split every batch.

## Provenance

hajimehoshi/ebiten skills/efficient-ebitengine-rendering/SKILL.md

## Links

- part of [Ebitengine](../repo/hajimehoshi--ebiten.md) (`repo:hajimehoshi/ebiten`): method:keep-ebitengine-draws-batchable-on-shared-atlases provenance names 'hajimehoshi ebiten'
- uses [Ebitengine](../tool/ebitengine.md) (`tool:ebitengine`): method:keep-ebitengine-draws-batchable-on-shared-atlases provenance names 'ebitengine'
