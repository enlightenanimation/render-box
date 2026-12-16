# Freeze image-to-3D quality tiers as a versioned contract

Method · `method:freeze-image-to-3d-quality-tiers-as-a-versioned-contract`

Expose a few named tiers (draft to extreme) with fixed grid size, steps, atlas size, face budget, guidance and memory need, each value traced to code, and bump the engine version whenever a tier value changes.

- Source: https://github.com/quentincls/localmesh-engine/blob/32987f5966330f70dac19182be1d92ad760a8506/docs/INSTALL.md
- First published 2026-09-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/Quentincls/localmesh-engine)
- Also called: frozen recipes, image to 3d presets, quality tiers

## When to use

A local generation engine is tuned by many knobs and results must be reproducible.

## Decide

A tier is a contract, not a knob; untested tiers say so.

## Inputs

Pipeline parameters and target hardware.

## Method

1) Define tiers in one table in code. 2) Document each value with its source line. 3) Gate tiers on memory with a stated tolerance. 4) Version the engine on any tier change.

## Expected artifact

Recipes page and tier table.

## Check

Docs values equal code values; output differs only by tier.

## Failure clue

Silent parameter drift between docs and code; tier claimed for hardware never measured.

## Provenance

https://github.com/Quentincls/localmesh-engine/blob/32987f5966330f70dac19182be1d92ad760a8506/docs/RECIPES.md

## Links

- part of [LocalMesh Engine](../repo/quentincls--localmesh-engine.md) (`repo:quentincls/localmesh-engine`): method:freeze-image-to-3d-quality-tiers-as-a-versioned-contract provenance names 'quentincls localmesh engine'
