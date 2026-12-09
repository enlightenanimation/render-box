# Decompose a reference image into objects, then generate and lay out each

Method · `method:decompose-a-reference-image-into-objects-then-generate-and-lay-out-each`

Use a reasoning VLM to list the objects and their placement in a reference image, generate each object as its own 3D asset, then assemble the scene in Blender.

- Also called: image to 3D scene, object-wise scene generation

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

post:1835014299263365560 (o1 + GPT-4V + Rodin Gen-1)

## Links

- uses [OpenAI o1](../project/openai-o1.md) (`project:openai-o1`)
- uses [Rodin Gen-1](../project/rodin-gen-1.md) (`project:rodin-gen-1`)
- uses [blender](../tool/blender.md) (`tool:blender`)

## Linked from

- [Build a specified 3D scene ground-first, then place objects](build-a-specified-scene-ground-first-then-place-objects.md) (`method:build-a-specified-scene-ground-first-then-place-objects`) alternative to this
