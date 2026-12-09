# Blender delivery mesh validation

Verifier · `verifier:blender-delivery-mesh-validate`

Headless check of delivery collections: fails on negative scale, unweighted or over-influenced vertices, open collision proxies, triangle budget and missing UVs; warns on unapplied transforms, doubles, ngons, .001 names and unparented sockets.

- Source: https://github.com/majidmanzarpour/blender-game-skills/blob/f5a1a73aad4a75911185df76dcafd60b1a506c6d/skills/blender-image-to-3d/scripts/validate.py
- Also called: game ready check, mesh validator, tri budget
- 'game ready check' also names, in rank order: `verifier:blender-game-asset-validation-checklist`

## Links

- part of [blender-game-skills](../repo/majidmanzarpour--blender-game-skills.md) (`repo:majidmanzarpour/blender-game-skills`): verifier:blender-delivery-mesh-validate locator names 'majidmanzarpour blender game skills'
- uses [blender](../tool/blender.md) (`tool:blender`): verifier:blender-delivery-mesh-validate locator names 'blender'
