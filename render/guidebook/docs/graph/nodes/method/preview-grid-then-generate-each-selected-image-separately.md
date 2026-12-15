# Preview a 3x3 grid, then generate each selected image separately

Method · `method:preview-grid-then-generate-each-selected-image-separately`

For a set of images from one subject, first generate one white-background 3x3 preview grid to agree style and compositions, then generate each chosen panel as its own full image from the original reference photos; the grid itself is never delivered as finals.

- Source: https://github.com/VaneAi888/vane-gpt-image-skills/blob/82cce89548afd91367e8a5286a2e37495ee27824/skills/vane-pet-new-year-portrait/SKILL.md
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/VaneAi888/vane-gpt-image-skills)
- Also called: contact sheet then finals, image set consistency, nine grid, preview grid

## When to use

A user wants a consistent series (portraits, covers, stickers) from reference photos and needs to choose before full renders.

## Decide

Spend one cheap grid on selection; regenerate finals one by one with the original references, not by cropping the grid.

## Inputs

Reference photos (front plus optional angles), theme, count.

## Method

Generate a portrait 3:4 white-background 3x3 grid of distinct compositions in the chosen style. Let the user pick the set or specific panels. For each pick, generate a separate full image citing the original photos and the chosen panel's design. Keep identity points (face, markings, outfit) fixed across the set.

## Expected artifact

Individually saved final images matching the chosen panels.

## Check

Each final shows the same subject identity and matches its chosen panel.

## Failure clue

Finals cropped from the grid look soft and drift from the reference subject.

## Provenance

https://github.com/VaneAi888/vane-gpt-image-skills/blob/82cce89548afd91367e8a5286a2e37495ee27824/skills/vane-pet-new-year-portrait/SKILL.md

## Links

- part of [Vane GPT Image Skills](../repo/vaneai888--vane-gpt-image-skills.md) (`repo:vaneai888/vane-gpt-image-skills`): method:preview-grid-then-generate-each-selected-image-separately provenance names 'vaneai888 vane gpt image skills'
