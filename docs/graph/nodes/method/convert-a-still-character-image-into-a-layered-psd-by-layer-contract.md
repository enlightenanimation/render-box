# Convert a still character image into a layered PSD by a layer contract

Method · `method:convert-a-still-character-image-into-a-layered-psd-by-layer-contract`

Turn one anime character still into a rig-ready layered PSD (hair, body, face parts, open/closed mouth and eyes) via GPU layer separation or image-model inpainting of hidden parts, assembled in a fixed back-to-front order and graded at three separate levels.

- Source: https://github.com/shinshin86/still2rig-psd/blob/86bad72d2cc40e80c17af20720d6a3d55fd53ce0/.agents/skills/still2rig-psd/SKILL.md
- First published 2026-08-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/shinshin86/still2rig-psd)
- Also called: anime rig psd, image to psd layers, live2d prep

## When to use

A static character image must become a Live2D-style rig source.

## Decide

Ask which separation route to use; never collapse the three QA levels into one 'done'.

## Inputs

Source image, chosen route, layer-map and expression configs.

## Method

1) Create a job with the CLI. 2) Separate layers (See-through on GPU, or image generation for hidden parts after user approval). 3) Import and assemble the PSD in the contract's order. 4) Run structural QA, then expression-file QA, then motion QA through a preview renderer.

## Expected artifact

Layered PSD plus QA report stating the level reached.

## Check

Structure readback; mouth and eye registration; motion contract thresholds.

## Failure clue

Placeholder mouths passing as finished; arm layers above the shirt; claims of a finished rig from a structural pass.

## Provenance

https://github.com/shinshin86/still2rig-psd/blob/86bad72d2cc40e80c17af20720d6a3d55fd53ce0/.agents/skills/still2rig-psd/SKILL.md

## Links

- part of [Still2Rig PSD](../repo/shinshin86--still2rig-psd.md) (`repo:shinshin86/still2rig-psd`): method:convert-a-still-character-image-into-a-layered-psd-by-layer-contract provenance names 'shinshin86 still2rig psd'
- uses [Live2D](../tool/live2d.md) (`tool:live2d`): method:convert-a-still-character-image-into-a-layered-psd-by-layer-contract trigger names 'live2d'

## Linked from

- [Still2Rig motion QA contract](../verifier/still2rig-motion-qa-contract.md) (`verifier:still2rig-motion-qa-contract`) verifies this
