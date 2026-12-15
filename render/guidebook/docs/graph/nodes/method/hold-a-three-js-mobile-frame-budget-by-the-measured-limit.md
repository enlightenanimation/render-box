# Hold a three.js scene to a mobile budget by its measured limiting resource

Method · `method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit`

Measure which of draw calls, fill rate, triangles or texture memory limits a three.js scene, then apply the matching fix (instancing or batching, pixel-ratio cap and adaptive resolution, LOD, KTX2) against a concrete per-frame budget.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/mobile-performance-budget/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: draw calls, instancing, mobile webgl, three.js performance
- 'draw calls' also names, in rank order: `method:budget-assets-per-target-platform`, `method:batch-repeated-threejs-meshes-into-instancedmesh-by-measured-draw-calls`, `method:optimize-threejs-games`
- 'instancing' also names, in rank order: `method:batch-repeated-threejs-meshes-into-instancedmesh-by-measured-draw-calls`
- 'three js performance' also names, in rank order: `method:optimize-threejs-games`

## When to use

A three.js scene stutters, overheats or reloads on phones, or repeats one object many times.

## Decide

Repeated identical geometry goes to InstancedMesh; differing props sharing a material go to BatchedMesh; GPU-bound views get a pixel-ratio cap of about 2; iOS crashes point at texture memory first.

## Inputs

The scene; a mid-range test device; frame-time readings.

## Method

Read renderer info right after render for calls and triangles; record 90th-percentile frame time with THREE.Timer; estimate texture memory; compare against budgets (roughly 100-150 calls, 100k-500k visible triangles, 100-200 MB textures, 16.7 or 8.3 ms frames); apply only the fix for the limiting resource; re-measure.

## Expected artifact

A scene within the budget with a live HUD of calls, triangles, memory and p90 frame time.

## Check

p90 frame time under budget on a mid-range Android device; draw calls drop by the instancing factor.

## Failure clue

A silent tab reload on iOS Safari means GPU memory ran out; averages that look fine with visible stutter mean you read the mean, not p90.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/integrations/grok/threejs-craft/skills/mobile-performance-budget/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit provenance names 'nirholas three ws'
- requires [three](../tool/three.md) (`tool:three`): method:hold-a-three-js-mobile-frame-budget-by-the-measured-limit method names 'three'
