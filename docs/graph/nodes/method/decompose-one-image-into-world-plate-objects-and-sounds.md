# Decompose one image into a world, a clean plate, objects and sounds

Method · `method:decompose-one-image-into-world-plate-objects-and-sounds`

Survey one image literally into JSON of rigid objects, generate each object as its own 3D model, remove them with a removal-only edit into a clean plate, build the world from the plate, then add sounds.

- Also called: clean plate, image to 3d scene, image to world, object extraction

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

- part of [image-blaster](../repo/neilsonnn--image-blaster.md) (`repo:neilsonnn/image-blaster`)
- uses [Gaussian splat PLY](../format/gaussian-ply.md) (`format:gaussian-ply`)
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`)
