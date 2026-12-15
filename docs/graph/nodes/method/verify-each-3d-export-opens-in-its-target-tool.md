# Verify each 3D export opens in its target tool

Method · `method:verify-each-3d-export-opens-in-its-target-tool`

Exports must be checked in the tools they target, after decoding any mesh compression, because a forgiving in-app viewer hides format bugs.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/139-forge-hardening-39-core-export-formats.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: export format check, gltf decode before export

## When to use

A service offers GLB, OBJ, STL, FBX, USDZ or PLY downloads of generated models.

## Decide

Decode compressed GLB meshes before converting; test in real importers, not the app viewer.

## Inputs

Stored model, list of export formats and target tools.

## Method

Decode meshopt or Draco data; convert per format with correct units and up axis; load each output in Blender headless and a reference loader; compare vertex and triangle counts and bounds with the source.

## Expected artifact

One file per format that imports cleanly.

## Check

Headless import per format reports matching counts and bounds; no importer errors.

## Failure clue

Files open in the app but fail or arrive empty in Blender or a slicer because compression was left in.

## Provenance

repo:nirholas/three.ws prompts/archive/139-forge-hardening-39-core-export-formats.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:verify-each-3d-export-opens-in-its-target-tool provenance names 'nirholas three ws'
- requires [blender](../tool/blender.md) (`tool:blender`): method:verify-each-3d-export-opens-in-its-target-tool method names 'blender'
