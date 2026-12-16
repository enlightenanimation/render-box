# Author procedural materials as typed image graphs with baked previews

Method · `method:author-procedural-materials-as-typed-image-graphs-with-baked-previews`

Build materials as node graphs whose ports carry typed images (height, normal, colour, mask), bake channels such as curvature, occlusion and thickness from geometry, and save a preview per recipe so each graph is checked by its picture.

- Source: https://github.com/siliconjungle/shapeshift-labs-ink-studio/blob/3f5b5d879dc37455867524953a4eafda1feb2f53/docs/material-recipe-library.md
- First published 2026-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/siliconjungle/shapeshift-labs-ink-studio)
- Also called: bake curvature occlusion, material graph, material recipes, procedural texture, substance-like graph

## When to use

A model must produce tileable or mesh-bound materials in code without a DCC application.

## Decide

Keep each operation typed (image kind, colour space) and bake geometry-derived channels before layering.

## Inputs

Mesh or SDF source, recipe graph JSON, noise and filter parameters, output channel list.

## Method

Write the recipe graph (noise, transforms, morphology, flood regions, curves, blends). Bake geometry maps (normal/height, occlusion, curvature, thickness, position/id) with explicit output controls. Layer and mask materials, expose a few named parameters with presets, export MaterialX or PBR channels, and render a gallery preview per recipe.

## Expected artifact

Material graph JSON, baked channel PNGs, a preview image per recipe.

## Check

Rebuild the gallery and compare previews with the committed ones; colour-managed channels stay in their declared space.

## Failure clue

Normals baked in the wrong space, sRGB applied to data channels, seams on UDIM borders.

## Provenance

siliconjungle/shapeshift-labs-ink-studio examples/bake-*/, examples/material-*/, examples/typed-*/, materials/recipes/ @3f5b5d8

## Links

- part of [shapeshift-labs-ink-studio](../repo/siliconjungle--shapeshift-labs-ink-studio.md) (`repo:siliconjungle/shapeshift-labs-ink-studio`): method:author-procedural-materials-as-typed-image-graphs-with-baked-previews provenance names 'siliconjungle shapeshift labs ink studio'
