# Split a mesh into textured parts with face conservation

Method · `method:split-a-mesh-into-textured-parts-with-face-conservation`

Segment a generated mesh into usable parts by welding vertices by position first, keeping each part's texture, folding tiny fragments into neighbours, and proving faces add up.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/134-forge-hardening-34-segment-and-parts-tool.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: connected components after weld, mesh part split, segment into parts

## When to use

A generated or scanned single mesh must become selectable, editable pieces.

## Decide

Use the light geometric split by default; a heavy learned part model only when healthy, else fall back with a note; a single smooth object gets an explanation, not one giant part.

## Inputs

Mesh with UVs and textures; fragment size threshold.

## Method

Weld duplicate vertices by position so UV seams do not cut parts; split into components; carry material and texture per part; merge components below the threshold into the touching neighbour; cap part count to something sane.

## Expected artifact

A GLB with named parts, each textured, plus per-part download.

## Check

Sum of part faces equals input faces (no missing or doubled faces); part count within bounds; heavy route falls back when unavailable.

## Failure clue

Hundreds of slivers along UV seams; parts losing their texture; counts that do not sum.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/134-forge-hardening-34-segment-and-parts-tool.md; 945-best3d-04-editable-parts.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:split-a-mesh-into-textured-parts-with-face-conservation provenance names 'nirholas three ws'
