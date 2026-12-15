# Retopologize headless with CurioMesh under a detail-loss guard

Method · `method:retopologize-headless-with-curiomesh-under-a-detail-loss-guard`

Turn a dense mesh into clean low-poly quads with CurioMesh in headless Blender: translate the person's wish into a Use preset and options, run Auto, read the numbers, and only accept results whose detail loss stays under the person's cap.

- Source: https://github.com/curiocrafter/curiomesh/blob/63266ffb6b76945e1ffa49fa595a5e6529a28bb4/docs/AGENTS.md
- First published 2025-08-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/CurioCrafter/CurioMesh)
- Also called: LOD generation, game-ready mesh, quad remesh, retopology
- 'quad remesh' also names, in rank order: `repo:curiocrafter/curiomesh`, `repo:hjwdzh/quadriflow`
- 'retopology' also names, in rank order: `skill:render-box-3d-game-ready-model-and-prop`, `repo:curiocrafter/curiomesh`, `repo:buaacyw/meshanythingv2`, `repo:hjwdzh/quadriflow`

## When to use

A scan, sculpt or high-poly asset must become a game-ready or animation-ready mesh, possibly in batches with LODs.

## Decide

Pick the nearest Use (game, film, print) and say the detail-loss cap aloud; never raise the cap without asking.

## Inputs

Mesh file (obj, fbx, glb, blend), face budget, regions needing loops (eyes, mouth, holes).

## Method

Ask what matters (budget, silhouette, loops in named places). Pick the Use, start Auto, wait, read face count, detail loss and defect counts. Choose the next tool by a fixed order (Auto, keep detail, face layout with seven face marks, rings round openings, tidy tools, auto fix). For batches run the headless runner per file, write LOD0-2, and bake a normal map.

## Expected artifact

Retopologised mesh, LODs and baked normal map with a numbers report.

## Check

Numbers within budget and cap, and the look-measure-report check.

## Failure clue

Face budget met by destroying the silhouette; loops placed by guess instead of marks on the mesh.

## Provenance

curiocrafter/curiomesh skills/curiomesh-retopo, curiomesh-game-budget, curiomesh-understand-intent, curiomesh-choose-tool

## Links

- part of [CurioMesh](../repo/curiocrafter--curiomesh.md) (`repo:curiocrafter/curiomesh`): method:retopologize-headless-with-curiomesh-under-a-detail-loss-guard summary names 'curiomesh'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:retopologize-headless-with-curiomesh-under-a-detail-loss-guard inputs names 'glb'
- uses [blender](../tool/blender.md) (`tool:blender`): method:retopologize-headless-with-curiomesh-under-a-detail-loss-guard summary names 'blender'

## Linked from

- [CurioMesh look-measure-report check](../verifier/curiomesh-look-measure-report-check.md) (`verifier:curiomesh-look-measure-report-check`) verifies this
