# Write procedural materials as row-and-tile text recipes

Method · `method:write-procedural-materials-as-row-and-tile-text-recipes`

Describe a procedural surface as indented text: named rows of tile chains (noise, shape, grid, mix) with parameters set or mapped from other rows, and outputs for colour, roughness and other channels.

- Source: https://github.com/markusmoenig/eldiron/blob/36dacda635c5d65dd776aaabd7026b195f3d8d8b/crates/materialz/docs/architecture.md
- First published 2022-01-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/markusmoenig/Eldiron)
- Also called: material recipe, node graph as text, procedural material text

## When to use

An agent must author or edit a tiling material without a node-graph GUI.

## Decide

Choose art, PBR or full BSDF mode; reference rows by id, forward references allowed, cycles are errors.

## Inputs

Material intent (e.g. running-bond bricks with weathering), the tile catalogue.

## Method

Write rows from base pattern to detail; wire parameters with "from row ... mapped a to b"; set defaults; output channels; render a preview tile and adjust.

## Expected artifact

A .material text file that evaluates on CPU and GPU identically.

## Check

Parse with unknown names and duplicates as errors; compare preview against canonical CPU tile.

## Failure clue

Unknown tile or parameter silently ignored in other systems; here it fails parse.

## Provenance

https://github.com/markusmoenig/Eldiron crates/materialz/docs/format.md; crates/materialz/examples/

## Links

- part of [eldiron](../repo/markusmoenig--eldiron.md) (`repo:markusmoenig/eldiron`): method:write-procedural-materials-as-row-and-tile-text-recipes provenance names 'markusmoenig eldiron'
- uses [Eldiron materialz .material text](../format/materialz-material.md) (`format:materialz-material`): method:write-procedural-materials-as-row-and-tile-text-recipes trigger names 'material'
