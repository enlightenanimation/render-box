# Read the reference image into a part inventory in a separate clean context first

Method · `method:read-an-image-into-a-part-inventory-in-a-clean-context-first`

A separate agent that sees only the image lists visible parts, needed hidden parts and per-part geometry cues, marking mobility uncertain; the author treats it as advisory.

- Source: https://github.com/NVlabs/USDCraft/blob/8522224eb333df7752bd7b8fe291720e3e54e467/tests/golden/prompts/observation_generation.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVlabs/USDCraft)
- Also called: image observation agent, part inventory, semantic inventory before modelling

## When to use

An image-conditioned 3D build where the author agent might over-read or under-read the picture.

## Decide

Isolate perception from construction; the text request wins on presence.

## Inputs

One image and a response schema; nothing else.

## Method

Inspect once; return parts, completions, cues and explicit uncertainty in short phrases; pass to the author.

## Expected artifact

A structured inventory JSON.

## Check

Author's model contains each inventoried part or states why it deviates.

## Failure clue

Observation agent guessing hidden mechanisms as fact.

## Provenance

NVlabs/USDCraft tests/golden/prompts/observation_generation.md, observation_reconstruction.md

## Links

- part of [usdcraft](../repo/nvlabs--usdcraft.md) (`repo:nvlabs/usdcraft`): method:read-an-image-into-a-part-inventory-in-a-clean-context-first provenance names 'nvlabs usdcraft'
