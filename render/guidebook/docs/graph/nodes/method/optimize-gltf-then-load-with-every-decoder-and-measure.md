# Optimize a glTF, load it with one all-decoder loader, then measure

Method · `method:optimize-gltf-then-load-with-every-decoder-and-measure`

Shrink a GLB with gltf-transform (Meshopt geometry, KTX2 or WebP textures, capped size), load it through one reused GLTFLoader wired to Draco, KTX2 and Meshopt, and compare bytes, decode time, draw calls, triangles and texture memory.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/load-and-optimize-gltf/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: draco loader, gltf optimize, ktx2, meshopt
- 'ktx2' also names, in rank order: `format:ktx2`

## When to use

A GLB goes into a web page, loads slowly, exceeds about 2 MB, or throws a missing-decoder error.

## Decide

KTX2 when many textures stay resident (scenes, mobile, XR) since it cuts GPU memory even if the file grows; WebP when one model must download fast and VRAM is not the limit; Meshopt over Draco unless a pipeline already uses Draco; keep named nodes or hierarchy when code addresses parts.

## Inputs

Source GLB; target device class; whether code references nodes by name.

## Method

Inspect the file; run optimize with explicit compression, texture codec and size cap (disable join/flatten for named parts and simplify for CAD); create one loader with all three decoders pinned to the same library version; load; frame the camera from the bounding sphere; record download bytes, texture VRAM, calls and triangles before and after.

## Expected artifact

An optimized GLB plus a before/after table of bytes, VRAM, draw calls and triangles.

## Check

Both variants load without decoder errors; named nodes still resolve; texture VRAM falls by the expected factor.

## Failure clue

Missing-decoder errors name which setter is absent; getObjectByName returning null after optimize means joined or flattened nodes.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/load-and-optimize-gltf/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:optimize-gltf-then-load-with-every-decoder-and-measure provenance names 'nirholas three ws'
- requires [three](../tool/three.md) (`tool:three`): method:optimize-gltf-then-load-with-every-decoder-and-measure method names 'three'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:optimize-gltf-then-load-with-every-decoder-and-measure summary names 'glb'
- uses [KTX2 (Basis Universal textures)](../format/ktx2.md) (`format:ktx2`): method:optimize-gltf-then-load-with-every-decoder-and-measure summary names 'ktx2'
- uses [gltf-transform](../tool/gltf-transform.md) (`tool:gltf-transform`): method:optimize-gltf-then-load-with-every-decoder-and-measure summary names 'gltf transform'

## Linked from

- [GLB structural diff with a severity gate](../verifier/glb-structural-diff-severity-gate.md) (`verifier:glb-structural-diff-severity-gate`) verifies this
