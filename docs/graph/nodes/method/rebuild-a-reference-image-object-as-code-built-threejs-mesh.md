# Rebuild a reference-image object as code-built Three.js mesh

Method · `method:rebuild-a-reference-image-object-as-code-built-threejs-mesh`

Rebuild an object from one reference image as TypeScript that builds the Three.js geometry from measured anchors and cross sections, with named pivots for parts and actions, keeping the source as the deliverable.

- Source: https://github.com/img2threejs/img2threejs-showcase/blob/102e5d68fe61c784c18b962f0e8c8cf872b92dc5/README.md
- First published 2026-07-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/img2threejs/img2threejs-showcase)
- Also called: code modelling, image to threejs, img2threejs, procedural mesh from photo
- 'code modelling' also names, in rank order: `method:pick-a-code-modelling-construction-per-part`
- 'img2threejs' also names, in rank order: `repo:img2threejs/img2threejs`, `method:sculpt-a-reference-image-into-procedural-threejs-pass-by-pass`, `repo:img2threejs/img2threejs-showcase`

## When to use

A single image of an object or character must become an inspectable, animatable 3D model without a mesh generator.

## Decide

Model from measured anchors and cross sections in code; split into named parts with pivots so actions can be triggered.

## Inputs

Reference image, measured anchor points and colours, part list.

## Method

Measure anchors and silhouettes from the reference; write cross-section profiles and sweep or loft them; build parts as separate meshes with pivots; bake channels (albedo, AO) where needed; register the study with metadata and actions; compare a render with the reference.

## Expected artifact

A TypeScript model module, a live viewer entry, provenance record.

## Check

Side-by-side render against the reference at the same view.

## Failure clue

Proportions drifting from the reference; parts sharing pivots so actions deform wrongly.

## Provenance

img2threejs/img2threejs-showcase src/demos/*, README.md

## Links

- part of [img2threejs-showcase](../repo/img2threejs--img2threejs-showcase.md) (`repo:img2threejs/img2threejs-showcase`): method:rebuild-a-reference-image-object-as-code-built-threejs-mesh provenance names 'img2threejs img2threejs showcase'
- uses [three](../tool/three.md) (`tool:three`): method:rebuild-a-reference-image-object-as-code-built-threejs-mesh summary names 'three'

## Linked from

- [img2threejs](../repo/img2threejs--img2threejs.md) (`repo:img2threejs/img2threejs`) cites this
