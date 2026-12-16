# Make gooey merging blobs with SVG filters

Method · `method:gooey-blob-system`

Merge overlapping shapes into one fluid mass with an SVG Gaussian blur followed by a colour-matrix alpha threshold, animating shapes so they fuse and separate by proximity.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/gooey-blob-system/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: gooey effect, metaball svg

## When to use

Organic shapes should merge and separate fluidly.

## Decide

Use blur plus threshold; plain blurred circles never merge.

## Inputs

SVG shapes, filter.

## Method

Define feGaussianBlur then feColorMatrix boosting and offsetting alpha; apply to group; animate positions.

## Expected artifact

A gooey blob SVG.

## Check

Shapes visibly bridge when close and split when apart.

## Failure clue

Soft blurry edges instead of crisp merged outline.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/gooey-blob-system/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:gooey-blob-system provenance names 'mengto skills'
