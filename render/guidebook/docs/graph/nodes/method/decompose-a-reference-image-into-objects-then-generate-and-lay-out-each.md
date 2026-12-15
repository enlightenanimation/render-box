# Decompose a reference image into objects, then generate and lay out each

Method · `method:decompose-a-reference-image-into-objects-then-generate-and-lay-out-each`

Use a reasoning VLM to list the objects and their placement in a reference image, generate each object as its own 3D asset, then assemble the scene in Blender.

- Source: no primary locator meeting the rule for this node type has been verified
- First published: unknown (no locator is recorded for it)
- Also called: image to 3D scene, object-wise scene generation
- 'image to 3d scene' also names, in rank order: `method:decompose-one-image-into-world-plate-objects-and-sounds`

## When to use

A whole scene must be built in 3D from one reference picture, beyond what single-object image-to-3D models handle.

## Decide

Split into per-object generation plus an explicit layout, not one scene-level generation.

## Inputs

Reference image; a reasoning VLM; an image-or-text-to-3D generator; Blender.

## Method

Ask the VLM for an object list with descriptions, rough sizes and positions; crop or describe each object; generate each asset; place by the layout; light and render from the reference viewpoint.

## Expected artifact

An editable Blender scene whose render resembles the reference composition.

## Check

Render from the estimated reference camera and compare object masks and positions with the reference (segmentation overlap).

## Failure clue

Objects at wrong scale or floating; missing small objects the VLM did not list.

## Provenance

saved reference (o1 + GPT-4V + Rodin Gen-1)

## Links

- uses [Rodin Gen-1](../project/rodin-gen-1.md) (`project:rodin-gen-1`): method:decompose-a-reference-image-into-objects-then-generate-and-lay-out-each provenance names 'rodin gen 1'
- uses [blender](../tool/blender.md) (`tool:blender`): method:decompose-a-reference-image-into-objects-then-generate-and-lay-out-each summary names 'blender'
