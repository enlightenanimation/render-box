# Rebuild an editable Three.js room from a RoomPlan scan

Method · `method:rebuild-an-editable-threejs-room-from-a-roomplan-scan`

Use phone scan geometry as measurement evidence and posed photos as visual evidence: convert to a measured baseline, model editable geometry, then compare renders against scan and photos.

- Also called: RoomPlan reconstruction, scan to Three.js

## When to use

A real room must become an editable web 3D scene.

## Decide

Trust measured dimensions; record uncertainty rather than inventing.

## Inputs

RoomPlan JSON or GLB scan, posed photos.

## Method

Resolve session and room transforms (meters, +Y up, floor zero); establish floor, walls, openings, ceiling steps; model objects; apply same transforms to photos and lights; compare orthographic scan renders and photos.

## Expected artifact

Editable Three.js room modules.

## Check

Overlay model on scan renders and photos from their poses.

## Failure clue

Sessions misaligned by assuming a shared frame; invented measurements.

## Provenance

wesbos/3d-model-anything .agents/skills/scan-to-threejs/SKILL.md

## Links

- part of [3D Model Anything](../repo/wesbos--3d-model-anything.md) (`repo:wesbos/3d-model-anything`)
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`)
- uses [three](../tool/three.md) (`tool:three`)
