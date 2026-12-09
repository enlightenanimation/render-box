# Texture unseen head regions from identity-gated synthesized views

Method · `method:texture-unseen-head-regions-from-identity-gated-synthesized-views`

A selfie covers little of the head; synthesize extra views, keep only those that pass an identity check, and project them for texture only, rather than inpainting the UV atlas.

- Also called: head texture completion, selfie to full head texture, synthetic view projection

## When to use

Photo-reconstructed avatar heads show template texture once the head turns.

## Decide

Use synthesized views for texture, never for geometry; never inpaint the UV atlas directly (seams).

## Inputs

Selfie, fitted head mesh with UVs, a view-synthesis model, an identity embedding.

## Method

Generate turned views; gate each by identity similarity to the selfie; project accepted views onto the mesh with visibility weighting; blend with the photographic projection; measure texel coverage.

## Expected artifact

A head texture with higher photographic coverage.

## Check

Coverage percentage rises; identity score stays above threshold; no UV seams.

## Failure clue

Seams across UV islands; a different-looking person in profile.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/736-plan-avatar-unseen-head-texture-synthesis.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`)
