# Place things in image prompts with screen bins, viewer frame and depth layers

Method · `method:spatial-layout-prompts-with-screen-bins`

Use coarse screen regions, viewer-frame relations, north-up pinned maps and foreground/background layers; avoid percentages, metric sizes and object-frame left/right; keep under about eight grouped constraints.

- Source: https://github.com/eren23/openflipbook/blob/862a75b51ade76aa66c3c2e89700bd5534ff5173/docs/research/09-spatial-prompting.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/eren23/openflipbook)
- Also called: layout clause, placement prompt, spatial prompting

## When to use

An image (map, scene, interior) must put named features in given places.

## Decide

Prefer channels models honour (bins, viewer frame, depth order, one size anchor) over precise numbers.

## Inputs

Feature list with intended thirds, depth order, one reference entity for size.

## Method

1. Assign each feature to a named third or extreme. 2. Phrase relations from the viewer. 3. Pin north for maps. 4. Group features by depth layer. 5. Ask for the whole sheet with nothing cropped and no collage panels.

## Expected artifact

An image whose features land in the named regions.

## Check

Detect features and compare their boxes with the requested bins.

## Failure clue

Left/right swapped: relation was phrased in the object frame.

## Provenance

eren23/openflipbook docs/research/09-spatial-prompting.md, tests/matrix_bench/prompts/recon_*.txt

## Links

- part of [openflipbook](../repo/eren23--openflipbook.md) (`repo:eren23/openflipbook`): method:spatial-layout-prompts-with-screen-bins provenance names 'eren23 openflipbook'
