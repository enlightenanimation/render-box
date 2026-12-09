# Blender asset QA gate

Verifier · `verifier:blender-asset-qa-gate`

Scripted mesh review: z-fighting, back-to-back faces, floating or inside-out parts, non-manifold and open edges, degenerate faces, duplicate verts, n-gons, unapplied scale, UVs, weights, grounding; per-profile limits plus multi-angle review sheets.

- Source: https://github.com/el4cteo/blender-skills/tree/main/skills/blender-asset-qa
- Licence: MIT
- Also called: asset review gate, mesh qa, qa_check.py, z-fighting check

## Links

- part of [blender-skills (EL4CTEO)](../repo/el4cteo--blender-skills.md) (`repo:el4cteo/blender-skills`)
- requires [blender](../tool/blender.md) (`tool:blender`)
- verifies [FBX](../format/fbx.md) (`format:fbx`)
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`)
