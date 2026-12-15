# Generate then review a sprite sheet against a grid checklist

Method · `method:generate-then-review-a-sprite-sheet-against-a-grid-checklist`

Ask an image model for a walk-cycle sprite sheet in a strict grid on a flat key colour, then have a vision model check grid layout, per-row directions, character consistency and empty cells before accepting it.

- Source: https://github.com/tensor2023/openpixel-rpg/blob/12e6feddcea5b4b2283826ec135ec07e6ee7ea50/README.md
- First published 2026-05-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/tensor2023/OpenPixel-RPG)
- Also called: VLM checklist, sprite sheet review, walk cycle grid
- 'vlm checklist' also names, in rank order: `verifier:top-down-game-map-constraint-review`

## When to use

Generated game characters need usable walk sheets.

## Decide

Fixed rows per direction, fixed frame count, no text or grid lines.

## Inputs

Character role and look, reference examples.

## Method

Prompt with rows (left, down, up walks, idle poses) and frame counts on pure green; review with a checklist prompt; regenerate on failure; cut cells by the grid.

## Expected artifact

Accepted sprite sheet.

## Check

Reviewer reports layout, direction and consistency pass.

## Failure clue

Frames merged across cells; character changes between rows.

## Provenance

tensor2023/openpixel-rpg GeoPixel/generators/character/prompts/

## Links

- part of [OpenPixel-RPG](../repo/tensor2023--openpixel-rpg.md) (`repo:tensor2023/openpixel-rpg`): method:generate-then-review-a-sprite-sheet-against-a-grid-checklist provenance names 'tensor2023 openpixel rpg'
