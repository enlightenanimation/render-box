# Bind camera roles to scripted beats instead of scene insertion order

Method · `method:bind-camera-roles-to-scripted-beats-instead-of-scene-insertion-order`

An edit can change when camera IDs are allocated by insertion order.

- Source: docs/methods-3d-camera.md#bind-camera-roles-to-scripted-beats-instead-of-scene-insertion-order
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-3d-camera.md#bind-camera-roles-to-scripted-beats-instead-of-scene-insertion-order)

## Decide

Use stable shot roles, bind each to one camera and keep active-role changes on the edit clock. Save camera and slot identifiers in each witness frame.

## Expected artifact

The same roles appear on the intended frames. An index-bound rival changes the cut when the cameras are reordered.

## Check

Build a close-up and wide camera showing two different marker positions. Reverse insertion order and replay both cuts.

## Failure clue

Build a close-up and wide camera showing two different marker positions.

## Provenance

[Pinned upstream reference](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/en/manual/graphics/cameras/index.md#L102) · [Upstream terms](https://github.com/stride3d/stride-docs/blob/1093e4487afb8c12bd24a004dac818fd3325109c/LICENSE.md) (MIT).
