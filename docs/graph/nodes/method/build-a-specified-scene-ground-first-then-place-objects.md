# Build a specified 3D scene ground-first, then place objects

Method · `method:build-a-specified-scene-ground-first-then-place-objects`

Pick the scene route from whether the user specified the look: library kit if not, terrain then placed props if yes, reconstruction only for enclosed high-fidelity interiors.

- Source: https://github.com/OpenDCAI/GameFactory-3A/blob/7a066e580d9d801379b317933861e9de53c3af03/agent_skills/asset_qa/3d_scene/SKILL.md
- Also called: scene strategy, worldplay vs layout

## When to use

A game or film needs a 3D environment and generative world reconstruction is one option.

## Decide

No specified appearance -> licence-checked library scene in the target engine. Specified look -> lay out ground/terrain first, then foreground objects. Indoor, enclosed, high fidelity -> reconstruction from one reference. State the chosen row; warn before using the unstable route elsewhere.

## Inputs

brief, reference image if any, target engine, licence constraints

## Method

Ask whether the look was specified; choose the row; for the ground-first route build terrain, then generate or fetch each prop and place it; when reconstruction drifts (geometry swimming, stretched occlusion depth, sky curtains, holes) explain the known limit and offer the ground-first route instead of re-rolling.

## Expected artifact

engine scene with ground and placed props, source and licence per asset

## Check

Walk the scene from the play camera; every asset has a recorded source and licence.

## Failure clue

Repeated rerolls of a reconstruction that keeps drifting; an outdoor horizon broken by a curtain of sky.

## Provenance

https://github.com/OpenDCAI/GameFactory-3A@7a066e580d9d agent_skills/asset_qa/3d_scene/SKILL.md

## Links

- alternative to [Decompose a reference image into objects, then generate and lay out each](decompose-a-reference-image-into-objects-then-generate-and-lay-out-each.md) (`method:decompose-a-reference-image-into-objects-then-generate-and-lay-out-each`): both place separately made objects instead of reconstructing a whole scene
- part of [GameFactory-3A](../repo/opendcai--gamefactory-3a.md) (`repo:opendcai/gamefactory-3a`)
