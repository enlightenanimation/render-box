# Choose open data sources per layer for a voxel city

Method · `method:choose-open-data-sources-per-layer-for-a-voxel-city`

Build a voxel city by picking a source per layer (buildings, land cover, trees, terrain) from what covers the place, translating each into shared classes, and comparing alternative source sets side by side.

- Source: repo:kunifujiwara/voxcity docs/examples/demo_data_sources.ipynb
- Also called: open geodata city model, voxcity data sources

## When to use

A 3D city block is needed for simulation or rendering from open data.

## Decide

Let the tool auto-select free sources by location; swap per layer when a comparison shows gaps.

## Inputs

Area polygon, voxel size, optional local building file with heights.

## Method

Run automatic source selection for the area; build the grid; build again with an alternative set; plot height, land cover and canopy layers side by side; use a local GeoPackage with a height column when public data is poor.

## Expected artifact

Voxel city grid with per-layer provenance.

## Check

Side-by-side layer plots show no missing buildings or canopy where imagery has them.

## Failure clue

Flat or empty districts because a global source lacks heights there.

## Provenance

repo:kunifujiwara/voxcity docs/examples/demo_data_sources.ipynb

## Links

- part of [VoxCity](../repo/kunifujiwara--voxcity.md) (`repo:kunifujiwara/voxcity`)

## Linked from

- [Build an isometric pixel city from cadastre, lidar and OSM with checker agents](build-an-isometric-pixel-city-from-cadastre-lidar-and-osm-with-checker-agents.md) (`method:build-an-isometric-pixel-city-from-cadastre-lidar-and-osm-with-checker-agents`) uses this
