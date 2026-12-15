# Fit texture atlas regions to per-part UVs and mesh

Method · `method:fit-texture-atlas-regions-to-per-part-uvs-and-mesh`

Detect each region of a texture atlas, give every source part its own UV rectangle or projection, cover caps and sidewalls of closed shapes separately, and reshape mesh edges to the texture contour rather than stretching the texture.

- Source: https://github.com/roble3/cc-blender-skill/blob/a2634b588e80265e796aa53f8ab178d75105c2af/plugin/skills/atlas-uv-fitting/SKILL.md
- First published 2026-04-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/RobLe3/cc-blender-skill)
- Also called: atlas UV fitting, closed surface UV coverage, decal mapping

## When to use

A provided texture pack must land 1:1 on a model and looks stretched, missing on backs or sides, or offset.

## Decide

Per-part UV islands mapped to detected atlas rectangles; when texture and mesh outlines disagree, move the mesh boundary to the texture.

## Inputs

Atlas image, model with named parts, region list.

## Method

Find atlas regions by alpha and colour; assign each part a region; unwrap or project each part into its rectangle; give front cap, back cap and sidewalls separate UV treatment; reshape boundary vertices to match region contours; check alpha decals and lightmaps; export GLB with textures embedded and re-check in a viewer.

## Expected artifact

Textured GLB with per-part UVs.

## Check

Turntable renders show textured backs and sides; region overlays align with part edges.

## Failure clue

Plain sidewalls on spin; texture slides because one projection plane covers a closed shape.

## Provenance

roble3/cc-blender-skill plugin/skills/atlas-uv-fitting, closed-surface-uv-coverage, texture-driven-mesh-fitting

## Links

- part of [cc-blender-skill](../repo/roble3--cc-blender-skill.md) (`repo:roble3/cc-blender-skill`): method:fit-texture-atlas-regions-to-per-part-uvs-and-mesh provenance names 'roble3 cc blender skill'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:fit-texture-atlas-regions-to-per-part-uvs-and-mesh method names 'glb'
- uses [blender](../tool/blender.md) (`tool:blender`): method:fit-texture-atlas-regions-to-per-part-uvs-and-mesh provenance names 'blender'
