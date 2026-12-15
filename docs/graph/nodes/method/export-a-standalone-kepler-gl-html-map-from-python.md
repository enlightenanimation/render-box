# Export a standalone kepler.gl HTML map from Python

Method · `method:export-a-standalone-kepler-gl-html-map-from-python`

Load a DataFrame, GeoDataFrame or GeoJSON into the keplergl Python package, set layer config, and save one HTML file that loads the renderer from a CDN and needs no build or server.

- Source: https://github.com/keplergl/kepler.gl/blob/97ccb7b49c8e1bc2281d446609195d1cfd796966/plugins/kepler.gl/skills/keplergl-python/SKILL.md
- First published 2018-02-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/keplergl/kepler.gl)
- Also called: geospatial html map, kepler python, keplergl export

## When to use

An agent must turn location data into an interactive map file.

## Decide

Python package for a file; the app/MCP skill for editing a live map.

## Inputs

Tabular or GeoJSON data, optional config.

## Method

Create a map; add data under a name; apply a saved config; save to HTML; open it headlessly to check it renders.

## Expected artifact

A standalone .html map.

## Check

The page loads and shows the expected layers.

## Failure clue

Column names not matching the config leave layers empty.

## Provenance

https://github.com/keplergl/kepler.gl/blob/97ccb7b49c8e1bc2281d446609195d1cfd796966/plugins/kepler.gl/skills/keplergl-python/SKILL.md; https://github.com/keplergl/kepler.gl/blob/97ccb7b49c8e1bc2281d446609195d1cfd796966/bindings/python/notebooks/GeoDataFrame.ipynb

## Links

- part of [kepler.gl](../repo/keplergl--kepler.gl.md) (`repo:keplergl/kepler.gl`): method:export-a-standalone-kepler-gl-html-map-from-python provenance names 'keplergl kepler gl'
- uses [GeoJSON](../format/geojson.md) (`format:geojson`): method:export-a-standalone-kepler-gl-html-map-from-python summary names 'geojson'
- uses [HTML](../format/html.md) (`format:html`): method:export-a-standalone-kepler-gl-html-map-from-python summary names 'html'
