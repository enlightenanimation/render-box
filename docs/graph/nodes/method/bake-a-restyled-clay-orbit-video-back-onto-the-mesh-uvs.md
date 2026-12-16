# Bake a restyled clay-orbit video back onto the mesh UVs

Method · `method:bake-a-restyled-clay-orbit-video-back-onto-the-mesh-uvs`

Use a video model only to restyle a known-camera clay orbit, then fit the frames back into one UV texture on the original mesh.

- Source: https://github.com/lovisdotio/video-to-texture/blob/b3e7d1112a53ca0b1e3cea1b862c34e59c286eb9/README.md
- Status: proposed
- First published 2026-10-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/lovisdotio/video-to-texture)
- Also called: AI texture from video, orbit projection texturing, video to texture
- 'video to texture' also names, in rank order: `repo:lovisdotio/video-to-texture`

## When to use

A mesh needs a stylised or photoreal texture and image models give inconsistent views.

## Decide

Keep geometry and cameras authoritative; let the generator change appearance only.

## Inputs

UV-unwrapped mesh; Blender clay orbit render with saved camera per frame; video-to-video model.

## Method

Render a clay orbit; restyle it with a video model keeping the camera move; for each frame project pixels through the known camera onto UV space; blend by view angle into one atlas.

## Expected artifact

One texture atlas (for example 4096 square) on the original mesh.

## Check

Re-render the textured mesh along the same orbit and compare with the restyled frames per frame.

## Failure clue

Seams or ghosting where the video model moved silhouettes away from the clay render.

## Provenance

github.com/lovisdotio/video-to-texture; saved reference

## Links

- implements [video-to-texture](../repo/lovisdotio--video-to-texture.md) (`repo:lovisdotio/video-to-texture`): method:bake-a-restyled-clay-orbit-video-back-onto-the-mesh-uvs provenance names 'lovisdotio video to texture'
- uses [blender](../tool/blender.md) (`tool:blender`): method:bake-a-restyled-clay-orbit-video-back-onto-the-mesh-uvs inputs names 'blender'
