# Author a simulation-ready articulated asset as SDK code with one owning agent

Method · `method:author-a-simulation-ready-articulated-asset-as-sdk-code-with-one-owner`

One clean-context author writes an executable model.py on a physics-typed SDK, compiles without rendering, inspects candidate renders, repairs defects itself; the host compiles, validates and stores USD.

- Source: https://github.com/NVlabs/USDCraft/blob/8522224eb333df7752bd7b8fe291720e3e54e467/tests/golden/prompts/generation_codex_text.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/NVlabs/USDCraft)
- Also called: programmatic articulated asset, simulation ready asset agent, text to usd, usdcraft
- 'usdcraft' also names, in rank order: `repo:nvlabs/usdcraft`

## When to use

Generating or reconstructing everyday objects (with joints, materials and physics) for a robot simulator.

## Decide

One author owns the final model, no delegation; candidate renders describe the output, never count as new target evidence; numbers come from measurement, never from pixel ratios.

## Inputs

Request text and/or one image; for reconstruction a source mesh plus a photo; SDK docs and examples.

## Method

1) Read the observation inventory if given. 2) Plan parts, joints and materials. 3) Write model.py. 4) Compile with rendering off; fix diagnostics. 5) Render candidate views and compare to the request. 6) Use overlap/contact probes and sampled poses as diagnostics. 7) For reconstruction keep reliable source dimensions and read colours from lit regions. 8) Finish; host compiles and persists.

## Expected artifact

model.py plus compiled USD asset and a record.

## Check

Host validation passes; physics action probes (drop, pick, task-specific) complete without problems.

## Failure clue

Treating QC warnings as permission to ship a known defect; taking sizes from perspective in a photo.

## Provenance

NVlabs/USDCraft tests/golden/prompts/*.md, usdcraft/generation/prompt.py, usdcraft/reconstruction/prompt.py, AGENTS.md

## Links

- part of [usdcraft](../repo/nvlabs--usdcraft.md) (`repo:nvlabs/usdcraft`): method:author-a-simulation-ready-articulated-asset-as-sdk-code-with-one-owner provenance names 'nvlabs usdcraft'
- uses [USD](../format/usd.md) (`format:usd`): method:author-a-simulation-ready-articulated-asset-as-sdk-code-with-one-owner summary names 'usd'

## Linked from

- [Physics action probes on generated USD assets](../verifier/physics-action-probes-on-generated-usd-assets.md) (`verifier:physics-action-probes-on-generated-usd-assets`) verifies this
