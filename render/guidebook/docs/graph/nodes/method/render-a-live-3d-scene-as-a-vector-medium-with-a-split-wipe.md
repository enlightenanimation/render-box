# Render a live 3D scene as a vector medium with a split wipe

Method · `method:render-a-live-3d-scene-as-a-vector-medium-with-a-split-wipe`

Run two synced renderers: a low-resolution pass encoding light and depth, and the full lit scene; pour a chosen medium (typography, sheet music, blueprint, terminal log, embroidery, circuit traces, contours) onto a 2D canvas sampled from the pass, with a pixel-aligned wipe to the 3D view.

- Source: https://github.com/codepawl/creator-generalist/blob/8d0e48ff552a804745e40123d19e9b540df8f40e/plugins/3d-generalist/skills/render-3d-as-anything/SKILL.md
- First published 2026-11-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/codepawl/creator-generalist)
- Also called: 3d as typography, blueprint render, contour render, npr from depth pass

## When to use

A moving 3D world should be shown as a graphic medium while staying in sync with the real 3D view.

## Decide

Sample a small light-plus-depth target for visibility and tint; draw the medium in world space projected by the same camera.

## Inputs

a live 3D scene, a medium recipe, identical viewport and camera for both renderers

## Method

Render the light (RGB) and eye distance (alpha) into a small offscreen target. Render the full scene clipped by a CSS split. Project world-space curves with the shared view-projection and draw the medium where the sample says the surface is visible, using its normal and tint. Check orbit stability over five frames and four-panel QA stills before export.

## Expected artifact

a page with medium, split and 3D views, and a 1080p60 capture

## Check

five-frame orbit stability gate passes; medium aligns pixel-for-pixel with the 3D view at the split

## Failure clue

medium swimming relative to geometry when the camera orbits; depth quantisation banding

## Provenance

codepawl/creator-generalist@8d0e48ff55 plugins/3d-generalist/skills/render-3d-as-anything/SKILL.md

## Links

- part of [creator-generalist](../repo/codepawl--creator-generalist.md) (`repo:codepawl/creator-generalist`): method:render-a-live-3d-scene-as-a-vector-medium-with-a-split-wipe provenance names 'codepawl creator generalist'
