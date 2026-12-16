# Transparent PNG asset generation with alpha verification

Method · `method:codex-gpt-image-2-5-flare`

Generate or edit sprites, ornaments and UI graphics with an image tool under an explicit asset contract (purpose, silhouette, padding, openings), then verify real transparency and fidelity rather than trusting RGBA mode, keeping originals byte for byte.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/codex-gpt-image-2-5-flare/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: alpha check, sprite generation, transparent png
- 'sprite generation' also names, in rank order: `method:route-sprite-requests-to-a-generated-master-or-a-deterministic-renderer`, `method:run-a-local-2d-game-asset-pipeline-with-style-guide-and-qa-repair`, `method:choose-generated-asset-sources-by-type-and-budget`

## When to use

Transparent game sprites, emblems or UI graphics from an image model.

## Decide

Never claim a model choice the tool does not expose; verify alpha by inspection, not by file mode.

## Inputs

Request, references, size and placement.

## Method

Write the asset contract; prompt with style, materials, silhouette, orientation, padding, transparent openings; generate; inspect silhouette, clipping, negative space, stray text; check alpha coverage and edges; copy into the project unchanged and compare hashes.

## Expected artifact

A verified transparent PNG in the project.

## Check

Corner and background pixels fully transparent, no halo fringe, hash of copied file equals original.

## Failure clue

Opaque checkerboard baked in, white fringes, invented model names.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/codex-gpt-image-2-5-flare/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:codex-gpt-image-2-5-flare provenance names 'mengto skills'

## Linked from

- [PNG alpha transparency check](../verifier/png-alpha-transparency-check.md) (`verifier:png-alpha-transparency-check`) verifies this
