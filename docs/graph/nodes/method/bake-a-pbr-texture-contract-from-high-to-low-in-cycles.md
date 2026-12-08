# Bake a PBR texture contract from high to low in Cycles

Method · `method:bake-a-pbr-texture-contract-from-high-to-low-in-cycles`

Bake normal and AO from HIGH to LOW with a cage, bake base colour, roughness and metallic from the low mesh's material, then rebuild materials as plain Principled BSDF on the images for glTF.

- Source: https://github.com/majidmanzarpour/blender-game-skills
- Also called: pbr bake glb, selected to active, texture baking

## When to use

A procedural or sculpted Blender asset must ship to a game engine as texture maps.

## Decide

Fixed map set and colour spaces (base colour and emissive sRGB, others Non-Color, OpenGL +Y normals unless the engine is DirectX); match sources by name; exclude transparent shells.

## Inputs

LOW and HIGH collections, resolution, cage extrusion and ray distance, margin.

## Method

Bake selected-to-active for normal and AO; route metallic through a temporary emission shader since Cycles has no metallic bake; pick the same material output Cycles renders; rebuild materials on the images; save a separate baked delivery file.

## Expected artifact

textures/ map masters and a baked .blend.

## Check

Round-trip import shows every image present; normal map green channel matches the engine convention.

## Failure clue

Teeth or garments catching rays from neighbours; corneas blocking the bake; black metallic maps.

## Provenance

https://github.com/majidmanzarpour/blender-game-skills (blender-image-to-3d/scripts/bake_maps.py, references/delivery-and-acceptance.md)

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`)
- requires [blender](../tool/blender.md) (`tool:blender`)
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`)
