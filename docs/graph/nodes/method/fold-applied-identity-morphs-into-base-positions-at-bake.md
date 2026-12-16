# Fold applied identity morphs into base positions at bake

Method · `method:fold-applied-identity-morphs-into-base-positions-at-bake`

When a parametric avatar is saved, bake the applied identity morph weights into vertex positions and ship only expression targets, cutting per-viewer morph-target memory.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/finish/_context/plan-specs/avatar-parametric-identity-morph-fold.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: bake morph targets, identity morph fold, morph target VRAM

## When to use

Hundreds of identity sliders are stored as morph targets but a served avatar only needs its final shape plus facial expressions.

## Decide

Fold identity morphs at bake; keep the expression set (for example 52 ARKit shapes).

## Inputs

Base mesh, identity morph targets and the saved weights, expression targets.

## Method

Sum weighted identity deltas into POSITION (and normals); drop identity targets; keep expression targets relative to the new base; re-export.

## Expected artifact

A smaller GLB with expression targets only.

## Check

Rendered shape equals the morphed original within tolerance; morph-target count and memory drop.

## Failure clue

Expressions offset wrongly because their deltas were authored on the unfolded base.

## Provenance

nirholas/three.ws@3c76d24 prompts/finish/_context/plan-specs/avatar-parametric-identity-morph-fold.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:fold-applied-identity-morphs-into-base-positions-at-bake provenance names 'nirholas three ws'
- uses [three](../tool/three.md) (`tool:three`): method:fold-applied-identity-morphs-into-base-positions-at-bake provenance names 'three'
