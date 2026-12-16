# Decompose one image into a world, a clean plate, objects and sounds

Method · `method:decompose-one-image-into-world-plate-objects-and-sounds`

Survey one image literally into JSON of rigid objects, generate each object as its own 3D model, remove them with a removal-only edit into a clean plate, build the world from the plate, then add sounds.

- Source: https://github.com/neilsonnn/image-blaster/blob/4acb43ba126a12358f71838d1b1a05e856b10eaf/.claude/agents/image-blast-plate.md
- First published 2026-04-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/neilsonnn/image-blaster)
- Also called: clean plate, image to 3d scene, image to world, object extraction
- 'clean plate' also names, in rank order: `style:footage-with-vfx`
- 'image to 3d scene' also names, in rank order: `method:decompose-a-reference-image-into-objects-then-generate-and-lay-out-each`

## When to use

One still image should become an explorable 3D environment with separately movable objects and sound.

## Decide

One atomic object per generation job; the plate prompt names only what to remove; the world prompt is the original caption minus removed objects.

## Inputs

Source image, project folder, image-edit, image-to-3D, world and SFX providers.

## Method

Write a literal survey (concrete evidence only, deduplicated objects with counts, no narrative words); fork one background agent per object; make the plate; generate the world from it; generate SFX per object and scene; place in an editor.

## Expected artifact

A world (splat and mesh), one GLB per object, a plate image and SFX files with sidecar request records.

## Check

Each object exists once; the plate no longer shows confirmed objects; the world shows none of them twice.

## Failure clue

Objects baked into the world and also generated separately, or grouped items generated as one mesh.

## Provenance

https://github.com/neilsonnn/image-blaster .claude/skills/

## Links

- part of [image-blaster](../repo/neilsonnn--image-blaster.md) (`repo:neilsonnn/image-blaster`): method:decompose-one-image-into-world-plate-objects-and-sounds provenance names 'neilsonnn image blaster'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:decompose-one-image-into-world-plate-objects-and-sounds expected_artifact names 'glb'
