# Generate a test landscape scene from elevation and OpenStreetMap

Method · `method:generate-a-test-landscape-scene-from-elevation-and-openstreetmap`

Build a real place as a CAD test scene: ground as one smooth B-spline solid from open elevation data, roads, buildings and trees from OpenStreetMap as simple parts, and objects stood at the sampled ground height.

- Source: https://github.com/partcad/partcad/blob/1e358c3fe054f065ba7e69f849b0ecbd3fc46286/ai-agents/common/skills/gen-landscape/SKILL.md
- Licence: Apache-2.0
- First published 2023-08-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/partcad/partcad)
- Also called: osm to cad, site model, terrain scene

## When to use

A product or robot must be tested on a real site at an address or coordinates.

## Decide

Use only open data (terrain tiles, Open Topo Data, OSM); never map data whose terms forbid it.

## Inputs

Address, point or corner pair; what to place and test.

## Method

1) Resolve the area. 2) Fetch elevation, fit a B-spline ground on a flat base at z=0. 3) Drape OSM features; one basic part per prop from public collections. 4) Write the landscape scene. 5) Place objects at sampled ground height. 6) Validate with the CLI.

## Expected artifact

A package with ground, draped features, props and a landscape scene.

## Check

Validation passes; objects rest on the ground with no gap or overlap.

## Failure clue

Objects float or sink because height was not sampled at their footprint.

## Provenance

partcad/partcad ai-agents/common/skills/des-landscape-gen/SKILL.md; docs/notes/landscapes.md

## Links

- part of [partcad](../repo/partcad--partcad.md) (`repo:partcad/partcad`): method:generate-a-test-landscape-scene-from-elevation-and-openstreetmap provenance names 'partcad partcad'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [OpenStreetMap](../project/openstreetmap.md) (`project:openstreetmap`): method:generate-a-test-landscape-scene-from-elevation-and-openstreetmap summary names 'openstreetmap'
