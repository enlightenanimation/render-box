# Render an SDF scene as prelit pixel-art points

Method · `method:render-an-sdf-scene-as-prelit-pixel-art-points`

Describe every shape as a signed distance function and bake light into surface points instead of shading per frame.

- Source: post:2122891141062574124
- Status: proposed
- Also called: render an sdf scene as prelit pixel-art points

## When to use

A picture or idea should become a rotatable pixel-art diorama in one HTML file without libraries.

## Decide

Describe every shape as a signed distance function and bake light into surface points instead of shading per frame.

## Inputs

Reference picture or scene description.

## Method

Write all shapes as SDFs; scatter points on their surfaces; compute light and shadow once and store each point colour; draw the points into a small canvas with a limited palette and scale it up; add drag to rotate and wheel to zoom.

## Expected artifact

Single HTML file showing a rotatable pixel-art diorama.

## Check

Rotate the view: palette count stays within the limit, silhouettes stay solid without holes, lighting stays consistent.

## Failure clue

Gaps between points at close zoom, or shading that turns with the camera.

## Provenance

post:2122891141062574124

## Linked from

- [Turn one SDF model into consistent multi-direction pixel sprites](turn-one-sdf-model-into-consistent-multi-direction-pixel-sprites.md) (`method:turn-one-sdf-model-into-consistent-multi-direction-pixel-sprites`) uses this
