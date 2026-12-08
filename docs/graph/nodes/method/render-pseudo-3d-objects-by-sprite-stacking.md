# Render pseudo-3D objects by sprite stacking

Method · `method:render-pseudo-3d-objects-by-sprite-stacking`

Draw an object as a stack of horizontal pixel slices offset vertically and rotated together, giving rotatable 3D-looking sprites without a 3D renderer.

- Also called: slice stacking, sprite stacking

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

post:2122596922645213379

## Linked from

- [Animate a sprite-stack character with a two-bone IK walk rig](animate-a-sprite-stack-character-with-a-two-bone-ik-walk-rig.md) (`method:animate-a-sprite-stack-character-with-a-two-bone-ik-walk-rig`) requires this
- [Render sprite-stack scenes with instanced slices and a G-buffer](render-sprite-stack-scenes-with-instanced-slices-and-a-gbuffer.md) (`method:render-sprite-stack-scenes-with-instanced-slices-and-a-gbuffer`) alternative to this
