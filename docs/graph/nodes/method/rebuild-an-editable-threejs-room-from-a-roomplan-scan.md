# Rebuild an editable Three.js room from a RoomPlan scan

Method · `method:rebuild-an-editable-threejs-room-from-a-roomplan-scan`

Use phone scan geometry as measurement evidence and posed photos as visual evidence: convert to a measured baseline, model editable geometry, then compare renders against scan and photos.

- Source: https://github.com/wesbos/3d-model-anything/blob/31b2dc9da3fb541e501f2f0936e55b32afb70ee8/.agents/skills/scan-to-threejs/SKILL.md
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/wesbos/3d-model-anything)
- Also called: RoomPlan reconstruction, scan to Three.js
- 'scan to three js' also names, in rank order: `repo:wesbos/3d-model-anything`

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

- part of [3D Model Anything](../repo/wesbos--3d-model-anything.md) (`repo:wesbos/3d-model-anything`): method:rebuild-an-editable-threejs-room-from-a-roomplan-scan provenance names 'wesbos 3d model anything'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:rebuild-an-editable-threejs-room-from-a-roomplan-scan inputs names 'glb'
- uses [three](../tool/three.md) (`tool:three`): method:rebuild-an-editable-threejs-room-from-a-roomplan-scan expected_artifact names 'three'
