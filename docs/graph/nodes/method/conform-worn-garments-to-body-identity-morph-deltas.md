# Conform worn garments to body identity morph deltas

Method · `method:conform-worn-garments-to-body-identity-morph-deltas`

Skin-weight rebinding moves garments with bones but not with body shape morphs; transfer the body's morph deltas onto worn garments and hair so they follow sculpted proportions.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/README.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: clothing follows body morph, garment conform, shape-aware garment

## When to use

Parametric bodies with many shape sliders wear catalogue garments.

## Decide

Bind each garment vertex to nearby body surface and apply the body's morph delta there, in editor and at bake.

## Inputs

Body mesh with identity morphs; garment meshes.

## Method

Precompute garment-to-body surface bindings; for each applied identity morph, carry its delta to garment vertices; keep an offset so cloth stays outside skin; repeat at bake.

## Expected artifact

Garments that follow chest, hip and jaw changes.

## Check

No skin poke-through or floating gaps across extreme slider settings, checked from four sides.

## Failure clue

Shirt keeps default silhouette when chest widens; hair floats off a wider head.

## Provenance

nirholas/three.ws@3c76d24 prompts/finish/_context/plan-specs/avatar-parametric-garment-morph-conform.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:conform-worn-garments-to-body-identity-morph-deltas provenance names 'nirholas three ws'
