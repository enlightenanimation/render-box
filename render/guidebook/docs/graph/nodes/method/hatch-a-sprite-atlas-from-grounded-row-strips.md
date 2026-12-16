# Hatch a sprite atlas from grounded row strips

Method · `method:hatch-a-sprite-atlas-from-grounded-row-strips`

Generate an animated character atlas by first making one canonical base image, then one generated row strip per animation state with the base attached as grounding, extracting frames deterministically into fixed transparent cells, and checking with contact sheets and preview videos.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/examples/hatch-pet/open-design.json
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: animation atlas, codex pet, sprite sheet generation

## When to use

A model must produce a consistent multi-state sprite sheet (idle, run, wave...) for a game or app pet.

## Decide

All visuals come from the image model; scripts only extract, validate and compose. Mirror a row only after the source row is approved.

## Inputs

Concept text or reference images, row list, cell size (192x208) and grid (8x9).

## Method

1) Generate the base pet in a fixed simple pixel style. 2) For each row, generate a strip with the base as an input image. 3) Chroma-key and extract frames into cells; keep effects attached to the silhouette. 4) Validate rows, compose the atlas, make a QA contact sheet and preview video. 5) Package.

## Expected artifact

spritesheet.png atlas, per-row frames, contact sheet, preview video, manifest.

## Check

Contact sheet shows the same character in every row; unused cells are transparent; each cell is exactly the declared size.

## Failure clue

Rows drawn without grounding drift in identity; floating effects create stray components after keying.

## Provenance

nexu-io/open-design plugins/_official/examples/hatch-pet/SKILL.md (upstream openai/skills hatch-pet) @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:hatch-a-sprite-atlas-from-grounded-row-strips provenance names 'nexu io open design'
- part of [openai/skills (hatch-pet)](../repo/openai--skills.md) (`repo:openai/skills`): method:hatch-a-sprite-atlas-from-grounded-row-strips provenance names 'openai skills hatch pet'
- uses [PNG](../format/png.md) (`format:png`): method:hatch-a-sprite-atlas-from-grounded-row-strips expected_artifact names 'png'
