# Choose a kepler.gl layer by geometry and animate it over time

Method · `method:choose-a-kepler-gl-layer-by-geometry-and-animate-it-over-time`

Pick the map layer from the data's geometry and question (points, arcs or flows for origin-destination, hexagon/grid/H3 for density, trips for paths over time), set colour by a field, and add a time filter to animate.

- Source: https://github.com/keplergl/kepler.gl/blob/97ccb7b49c8e1bc2281d446609195d1cfd796966/plugins/kepler.gl/skills/kepler-gl-app/SKILL.md
- First published 2018-02-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/keplergl/kepler.gl)
- Also called: flow map, hexbin, kepler layers, trip animation

## When to use

Showing location data on a kepler.gl map surface.

## Decide

Geometry and question decide the layer; time column decides animation; comparisons go side by side.

## Inputs

Dataset with fields.

## Method

Inspect fields; choose layer type and columns; set colour and size scales; add a time-range filter for animation; set basemap; read the map bounds to confirm.

## Expected artifact

A configured map.

## Check

Layer shows data in the expected area and animates across the time range.

## Failure clue

Wrong lat/lng column order puts points off the map.

## Provenance

https://github.com/keplergl/kepler.gl/blob/97ccb7b49c8e1bc2281d446609195d1cfd796966/plugins/kepler.gl/skills/kepler-gl-app/SKILL.md; https://github.com/keplergl/kepler.gl/blob/97ccb7b49c8e1bc2281d446609195d1cfd796966/docs/user-guides/

## Links

- part of [kepler.gl](../repo/keplergl--kepler.gl.md) (`repo:keplergl/kepler.gl`): method:choose-a-kepler-gl-layer-by-geometry-and-animate-it-over-time trigger names 'kepler gl'
