# Batch repeated three.js meshes into InstancedMesh by measured draw calls

Method · `method:batch-repeated-threejs-meshes-into-instancedmesh-by-measured-draw-calls`

Replace one Mesh per repeated prop with one InstancedMesh per geometry and material pair, and drive thousands of moving entities from a flat state buffer with batched matrix writes; adopt only with before and after draw-call and frame-time numbers.

- Source: https://github.com/PlayableIntelligence/game-creator/blob/53676bd2a524989745ce7cbd4128c17e8a20dd3d/skills/threejs-perf/SKILL.md
- First published 2026-01-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/PlayableIntelligence/game-creator)
- Also called: draw calls, instancing, threejs performance
- 'draw calls' also names, in rank order: `method:budget-assets-per-target-platform`, `method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit`, `method:optimize-threejs-games`
- 'instancing' also names, in rank order: `method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit`

## When to use

A three.js scene has 100+ repeated objects, draw calls above about 500, or thousands of moving entities.

## Decide

Instance when geometry and material are shared; skip it for few unique meshes or per-object shaders.

## Inputs

Scene with repeated objects; a scripted headless benchmark.

## Method

1) Measure draw calls and render CPU p95. 2) Group objects by geometry plus material. 3) Build one InstancedMesh per group and set matrices once for static sets. 4) For moving sets keep positions in typed arrays and write all matrices per frame, then flag the buffer. 5) Re-measure.

## Expected artifact

Fewer draw calls and a benchmark table.

## Check

Draw calls fall to roughly one per group and p95 frame time drops; screenshots match.

## Failure clue

Forgetting to flag the instance matrix as updated, or per-instance materials that defeat batching.

## Provenance

https://github.com/PlayableIntelligence/game-creator/blob/53676bd2a524989745ce7cbd4128c17e8a20dd3d/skills/threejs-perf/SKILL.md

## Links

- part of [game-creator](../repo/playableintelligence--game-creator.md) (`repo:playableintelligence/game-creator`): method:batch-repeated-threejs-meshes-into-instancedmesh-by-measured-draw-calls provenance names 'playableintelligence game creator'
- uses [three](../tool/three.md) (`tool:three`): method:batch-repeated-threejs-meshes-into-instancedmesh-by-measured-draw-calls trigger names 'three'
