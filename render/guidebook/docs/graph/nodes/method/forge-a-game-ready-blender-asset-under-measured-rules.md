# Forge a game-ready Blender asset under measured rules

Method · `method:forge-a-game-ready-blender-asset-under-measured-rules`

Make or fix a 3D asset through staged config, brief, source, import, cleanup, texturing, rig, animate, optimise and export in Blender over MCP, following measured rules: metres, transparent single-view concepts, T-pose measured for bipeds, merge-by-distance only when safe, apply geometry nodes before glTF export, audit materials, log licences.

- Source: https://github.com/elithril/blender-kiln/blob/63c229f7c2179c0e0557e1557914c16e20c55b4c/plugin/SKILL.md
- First published 2026-04-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/elithril/blender-kiln)
- Also called: blender asset pipeline, blender mcp workflow, game ready glb

## When to use

A person wants a prop or character as GLB/FBX/USDZ from text, an image or a marketplace, or brings a broken or heavy model to fix.

## Decide

Build in headless Blender when the user file is open; single-view generation unless real multi-view photos exist; keep the .blend procedural while exporting an applied mesh.

## Inputs

Brief or reference; target platform and budget; source (generate, marketplace, scan).

## Method

Configure target and units; write the brief; source or generate a transparent concept; import and measure (dimensions, pose angles, duplicates); clean up (merge by distance only on smooth meshes and after scale), retopo/decimate; texture (CC0 scans or bakes); rig and animate; optimise (LODs, compression); run a material export audit; export with modifiers applied only where needed; log every source licence; review renders in rounds.

## Expected artifact

Real-size, named, textured GLB/FBX/USDZ plus .blend and a build log.

## Check

Reopen the exported file and compare triangle count, materials and dimensions with the .blend; render previews; check pose angles before rigging.

## Failure clue

Geometry-nodes asset exported as a few triangles; faceted low-poly re-smoothed by a plain merge; user .blend overwritten.

## Provenance

https://github.com/elithril/blender-kiln/blob/63c229f7c2179c0e0557e1557914c16e20c55b4c/plugin/SKILL.md

## Links

- part of [blender-kiln](../repo/elithril--blender-kiln.md) (`repo:elithril/blender-kiln`): method:forge-a-game-ready-blender-asset-under-measured-rules provenance names 'elithril blender kiln'
- uses [FBX](../format/fbx.md) (`format:fbx`): method:forge-a-game-ready-blender-asset-under-measured-rules trigger names 'fbx'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:forge-a-game-ready-blender-asset-under-measured-rules trigger names 'glb'
- uses [STL](../format/stl.md) (`format:stl`): read in elithril/blender-kiln at 63c229f7c217: CHANGELOG.md names 'stl'
- uses [USDZ](../format/usdz.md) (`format:usdz`): method:forge-a-game-ready-blender-asset-under-measured-rules trigger names 'usdz'
- uses [blender](../tool/blender.md) (`tool:blender`): method:forge-a-game-ready-blender-asset-under-measured-rules summary names 'blender'

## Linked from

- [Asset brief bench with ground-truth compare](../verifier/kiln-brief-bench-with-ground-truth-compare.md) (`verifier:kiln-brief-bench-with-ground-truth-compare`) verifies this
