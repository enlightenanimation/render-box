# Turn a lidar scan into a measured IFC twin

Method · `method:turn-a-lidar-scan-into-a-measured-ifc-twin`

Ingest point clouds to COPC, fit floor, wall and ceiling planes, vectorize a floor-height slice into walls, doors and rooms, extrude, and export USD, glTF and IFC walls and spaces.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/awaiting-owner/204-twin-05-reality-capture-to-twin.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: point cloud to IFC, reality capture twin, scan to BIM

## When to use

A lidar or photogrammetry scan must become a measured, editable building model.

## Decide

Use RANSAC planes for structure; vectorize a horizontal slice for plan geometry; keep the cloud as a reference layer.

## Inputs

LAS/LAZ/E57/PLY cloud; floor plan vectorizer.

## Method

Read, reproject and denoise with PDAL to COPC; stream with LOD; fit planes (Open3D RANSAC); slice at floor height, rasterize and vectorize walls/doors/rooms; extrude walls; export USD and glTF; write IfcWall and IfcSpace with web-ifc; load existing IFC beside the scan for clash checks.

## Expected artifact

COPC tiles, USD/glTF twin, an IFC4 file.

## Check

Measured span vs reference within centimetres; IFC validates clean in IfcOpenShell.

## Failure clue

Plan drawn at the wrong scale; walls doubled from both faces of a thick plane.

## Provenance

nirholas/three.ws@3c76d24 prompts/awaiting-owner/204-twin-05-reality-capture-to-twin.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:turn-a-lidar-scan-into-a-measured-ifc-twin provenance names 'nirholas three ws'
- requires [IfcOpenShell](../repo/ifcopenshell--ifcopenshell.md) (`repo:ifcopenshell/ifcopenshell`): method:turn-a-lidar-scan-into-a-measured-ifc-twin method names 'ifc'
- uses [Potree](../repo/potree--potree.md) (`repo:potree/potree`): read in nirholas/three.ws at 3c76d2481b49: prompts/awaiting-owner/204-twin-05-reality-capture-to-twin.md names 'potree'
