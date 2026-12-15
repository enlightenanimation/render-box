# Render pseudo-3D objects by sprite stacking

Method · `method:render-pseudo-3d-objects-by-sprite-stacking`

Draw an object as a stack of horizontal pixel slices offset vertically and rotated together, giving rotatable 3D-looking sprites without a 3D renderer.

- Source: https://github.com/loktar00/sprite-stack-animation/blob/db7b2bb10ddc41c0d5c9539015062a24c3b1ac30/skills/animated-sprite-stacks/SKILL.md
- First published 2026-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/loktar00/sprite-stack-animation)
- Also called: slice stacking

## When to use

A pixel-art game or shot needs objects that rotate convincingly while staying pixel art.

## Decide

Use stacked slices when the object is roughly extruded and the camera is top-down or three-quarter.

## Inputs

N horizontal slice sprites of the object (can be generated or cut from a voxel model); rotation angle.

## Method

For each slice from bottom to top, rotate it by the view angle and draw it shifted up by one pixel per layer.

## Expected artifact

A rotating object that reads as 3D at any angle.

## Check

Render a full turn and compare silhouettes against a voxel or mesh reference at several angles.

## Failure clue

Gaps between layers at steep angles; tall thin features breaking up.

## Provenance

saved reference

## Links

- part of [sprite-stack-animation](../repo/loktar00--sprite-stack-animation.md) (`repo:loktar00/sprite-stack-animation`): graph-locators.json: definition read in loktar00/sprite-stack-animation at db7b2bb10ddc41c0d5c9539015062a24c3b1ac30, skills/animated-sprite-stacks/SKILL.md

## Linked from

- [Render sprite-stack scenes with instanced slices and a G-buffer](render-sprite-stack-scenes-with-instanced-slices-and-a-gbuffer.md) (`method:render-sprite-stack-scenes-with-instanced-slices-and-a-gbuffer`) alternative to this
