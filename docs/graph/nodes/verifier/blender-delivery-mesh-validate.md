# Blender delivery mesh validation

Verifier · `verifier:blender-delivery-mesh-validate`

Headless check of delivery collections: fails on negative scale, unweighted or over-influenced vertices, open collision proxies, triangle budget and missing UVs; warns on unapplied transforms, doubles, ngons, .001 names and unparented sockets.

- Source: https://github.com/majidmanzarpour/blender-game-skills (blender-image-to-3d/scripts/validate.py)
- Also called: game ready check, mesh validator, tri budget

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`)
- requires [blender](../tool/blender.md) (`tool:blender`)
- verifies [FBX](../format/fbx.md) (`format:fbx`)
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`)
