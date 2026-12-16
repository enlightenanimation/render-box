# Reconstruct a reference image as a primitive-only three.js scene

Method · `method:reconstruct-a-reference-image-as-a-primitive-only-threejs-scene`

Turn a low-poly, voxel or isometric reference picture into one plain HTML three.js file built only from boxes, cylinders, cones and spheres, after writing an inventory of camera, palette, grid and objects.

- Source: https://github.com/jasonkneen/tiny-world-builder/blob/9b92e1b86e49275e881cea56f4eeb3d23f8877ce/.agents/skills/threejs-primitive-reconstructor/references/reconstruction-prompt.md
- First published 2026-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/jasonkneen/tiny-world-builder)
- Also called: image to three.js, isometric diorama code, primitive reconstruction
- 'image to three js' also names, in rank order: `method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass`

## When to use

A stylized game-art image should become an editable code scene.

## Decide

Primitives on integer or half-integer tile coordinates and matte materials; on a load error, fall back to the plain import-map template before debugging.

## Inputs

One reference image.

## Method

Inspect the image; write an inventory (camera angles, 8-15 hex colours, grid and base, structures with positions and sizes, nature, details, sky, optional animation) and put it atop the script; build one self-contained HTML with import map; frame the camera so the asset is visible at load.

## Expected artifact

A single HTML file that renders the scene immediately.

## Check

Render a still and compare silhouettes and palette with the reference side by side.

## Failure clue

Blank canvas from module or wrapper loading; objects off grid.

## Provenance

tiny-world-builder threejs-primitive-reconstructor skill and prompt

## Links

- part of [Tiny World Builder](../repo/jasonkneen--tiny-world-builder.md) (`repo:jasonkneen/tiny-world-builder`): method:reconstruct-a-reference-image-as-a-primitive-only-threejs-scene provenance names 'tiny world builder'
- uses [HTML](../format/html.md) (`format:html`): method:reconstruct-a-reference-image-as-a-primitive-only-threejs-scene summary names 'html'
- uses [three](../tool/three.md) (`tool:three`): method:reconstruct-a-reference-image-as-a-primitive-only-threejs-scene summary names 'three'

## Linked from

- [Sculpt a reference image into procedural Three.js pass by pass](sculpt-a-reference-image-into-procedural-threejs-pass-by-pass.md) (`method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass`) alternative to this
