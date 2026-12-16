# Composite PBR texture sets per map into one GLB material

Method · `method:composite-pbr-texture-sets-per-map-into-one-glb-material`

Combine two or more PBR texture sets into one by applying the same crop-and-overlay layout to the diffuse, normal and roughness/ARM maps separately, then package the result as a GLB material.

- Source: https://github.com/julian-adv/openmmo/blob/9a16506ea5479fc0ca5bf3b51b06383ab5f55d29/.claude/commands/compose-texture.md
- First published 2025-08-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/Julian-adv/OpenMMO)
- Also called: pbr map merge, texture compositing

## When to use

A surface needs one material made from several texture sets, such as plaster with wooden edge strips.

## Decide

Composite each map type with the identical geometry so channels stay aligned.

## Inputs

Source texture folders of equal size, a layout description, output name.

## Method

1) Identify diffuse, normal and ARM files and check sizes. 2) For each map run the same crop and composite layout. 3) Package as GLB with glTF Transform. 4) Register in the catalogue.

## Expected artifact

A combined texture set and a GLB carrying it.

## Check

Overlay the three maps: seams fall at the same pixels in each.

## Failure clue

Normal map composited with a different offset than diffuse.

## Provenance

julian-adv/openmmo .claude/commands/compose-texture.md

## Links

- part of [OpenMMO](../repo/julian-adv--openmmo.md) (`repo:julian-adv/openmmo`): method:composite-pbr-texture-sets-per-map-into-one-glb-material provenance names 'julian adv openmmo'
- requires [gltf-transform](../tool/gltf-transform.md) (`tool:gltf-transform`): method:composite-pbr-texture-sets-per-map-into-one-glb-material method names 'gltf transform'
- uses [imagemagick](../tool/imagemagick.md) (`tool:imagemagick`): read in julian-adv/openmmo at c3ef8b4c1634: .claude/commands/compose-texture.md names 'imagemagick'
