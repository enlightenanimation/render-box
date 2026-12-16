# Export generated plants with growth animation by default

Method · `method:export-generated-plants-with-growth-animation-by-default`

Every generated tree, vine or crop ships with a growth animation baked as morph targets plus a root bone: branches grow causally from parent tips, leaves pop with springy overshoot, crops follow staged development with a fixed stem base.

- Source: https://github.com/koerye/foliage-mass-prototype/blob/f875982283371b958a6f3e0aa26d4707b14ddcf6/docs/growth-animation-algorithm.md
- First published 2026-11-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/koerye/foliage-mass-prototype)
- Also called: crop growth stages, plant growth animation, tree growth morph targets

## When to use

Procedural vegetation must be delivered animated to an engine.

## Decide

Growth on by default; static export only when explicitly requested.

## Inputs

Plant graph (spine, branches, leaves), growth preset.

## Method

Advance wood along topology so unsprouted twigs follow their parent tip; sweep vines ring by ring against the host; pop leaves and fruit with calibrated overshoot in a golden-angle cascade; for crops anchor the base and grow from the apex through stages; bake to morph targets and skin; export.

## Expected artifact

GLB/glTF/FBX with playable growth clips.

## Check

No floating branches at any frame; base drift under tolerance; clips play on import.

## Failure clue

Detached twigs mid-growth; leaves shrinking back into stems.

## Provenance

koerye/foliage-mass-prototype AGENTS.md, docs/growth-animation-algorithm.md

## Links

- part of [Vegetation Studio (foliage-mass-prototype)](../repo/koerye--foliage-mass-prototype.md) (`repo:koerye/foliage-mass-prototype`): method:export-generated-plants-with-growth-animation-by-default provenance names 'koerye foliage mass prototype'
- uses [FBX](../format/fbx.md) (`format:fbx`): method:export-generated-plants-with-growth-animation-by-default expected_artifact names 'fbx'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:export-generated-plants-with-growth-animation-by-default expected_artifact names 'glb'
