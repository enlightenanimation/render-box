# Render Figma files headlessly to raster and vector

Method · `method:render-figma-files-headlessly-to-raster-and-vector`

Parse .fig binaries or REST JSON into an editable scene and render it without a browser to PNG, JPEG, WebP, PDF or SVG through a WASM canvas engine.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/packages/grida-canvas-sdk-render-figma/lib.ts
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: fig to png, fig-kiwi, figma headless render, refig

## When to use

Design files must be turned into images or vectors in a pipeline.

## Decide

Use the .fig parser for files and clipboard, the REST converter for API JSON; output format per consumer.

## Inputs

A .fig file or REST JSON, node ids.

## Method

Decode the fig-kiwi binary; convert to the canvas schema; render the chosen nodes with the WASM renderer; write the files; add fixtures for each new node type.

## Expected artifact

Rendered PNG/PDF/SVG files.

## Check

Fixture renders match goldens; unsupported nodes are reported.

## Failure clue

A Figma update breaks the kiwi schema and paste fails.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/packages/grida-canvas-sdk-render-figma/AGENTS.md; https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/io-figma/SKILL.md

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:render-figma-files-headlessly-to-raster-and-vector provenance names 'gridaco grida'
- uses [PNG](../format/png.md) (`format:png`): method:render-figma-files-headlessly-to-raster-and-vector summary names 'png'
- uses [SVG](../format/svg.md) (`format:svg`): method:render-figma-files-headlessly-to-raster-and-vector summary names 'svg'
