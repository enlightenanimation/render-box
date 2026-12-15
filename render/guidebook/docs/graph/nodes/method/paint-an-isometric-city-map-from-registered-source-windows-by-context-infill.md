# Paint an isometric city map from registered source windows by context infill

Method · `method:paint-an-isometric-city-map-from-registered-source-windows-by-context-infill`

Render a registered isometric source of a real place, style one landmark window as a pilot, check it against the source and photos, then paint neighbouring 1024 px windows with context infill and hash-guarded repairs.

- Source: https://github.com/statecraft-labs/isometric-cities/blob/c4f26475fc87c74177b1feef2b77a968a0d89cfa/AGENTS.md
- First published 2026-11-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Statecraft-Labs/isometric-cities)
- Also called: context infill, isometric city, map styling, pixel map, tiled image generation

## When to use

A stylized isometric map of a real location must stay geographically faithful across a large canvas.

## Decide

Improve source data (aerial, DSM, mesh, roof colours) before changing prompts; pilot one window before expanding.

## Inputs

Place name or coordinates; licensed imagery or OSM/terrain starter; image model on a local GPU.

## Method

Resolve the place and render an untextured or photographic source with a recorded camera. Crop one native 1024 square around a landmark cluster; try at most two treatments in separate outputs. Compare art, source and photos for silhouettes, scale, invented buildings and lost courtyards; save findings bound to hashes. Expand window by window using neighbours as context; protect open water and parks from invented buildings. Replay reviewed colour masks or bounded repairs bound to source and prior-pixel hashes. Export viewer, film and social cuts with attribution.

## Expected artifact

A large registered map image, explorer, film and social exports with attribution sidecars.

## Check

Overlap bands inspected for seams; landmark crops compared beside source; registration and hash guards pass in tests.

## Failure clue

Invented islands in water, buildings in parks, roofs coloured at random, a source/art pair sharing the same wrong geometry.

## Provenance

Statecraft-Labs/isometric-cities AGENTS.md; docs/workflow.md @c4f26475

## Links

- part of [isometric-cities](../repo/statecraft-labs--isometric-cities.md) (`repo:statecraft-labs/isometric-cities`): method:paint-an-isometric-city-map-from-registered-source-windows-by-context-infill provenance names 'statecraft labs isometric cities'

## Linked from

- [Build an isometric pixel city from cadastre, lidar and OSM with checker agents](build-an-isometric-pixel-city-from-cadastre-lidar-and-osm-with-checker-agents.md) (`method:build-an-isometric-pixel-city-from-cadastre-lidar-and-osm-with-checker-agents`) alternative to this
- [Source-art registration and hash guard](../verifier/source-art-registration-hash-guard.md) (`verifier:source-art-registration-hash-guard`) verifies this
