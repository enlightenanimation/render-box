# Verify each 3D export opens in its target tool

Method · `method:verify-each-3d-export-opens-in-its-target-tool`

Exports must be checked in the tools they target, after decoding any mesh compression, because a forgiving in-app viewer hides format bugs.

- Source: repo:nirholas/three.ws prompts/archive/139-forge-hardening-39-core-export-formats.md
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

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`)
- requires [blender](../tool/blender.md) (`tool:blender`)
- requires [meshoptimizer](../tool/meshoptimizer.md) (`tool:meshoptimizer`)
