# Export simulation-ready OpenUSD with convex collision

Method · `method:export-simulation-ready-openusd-with-convex-collision`

Export a generated mesh to USD with units, up axis, preview materials, convex-decomposed collision, mass from volume times a category density, semantic labels and skeletons, then validate every file.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/prompts/archive/864-nvidia-14-openusd-simready-export.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: simready usd, usd physics export

## When to use

Assets must drop into Omniverse, Isaac Sim or another USD physics stage.

## Decide

Use open-source convex decomposition and record the physics method in asset metadata.

## Inputs

GLB, category, density table, rig if any.

## Method

Write meshes, normals, UVs and UsdPreviewSurface with metersPerUnit, upAxis, default prim and kind; decompose with CoACD or V-HACD into UsdPhysics colliders; set rigid body and mass; add class labels and UsdSkel for rigs; emit usd, usda and usdz.

## Expected artifact

Validated .usd/.usda/.usdz per asset.

## Check

usdchecker and the asset validator report zero errors; a drop test settles the prop on a plane.

## Failure clue

Assets fall through the floor or load at the wrong scale in a simulator.

## Provenance

repo:nirholas/three.ws prompts/archive/864-nvidia-14-openusd-simready-export.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:export-simulation-ready-openusd-with-convex-collision provenance names 'nirholas three ws'
- uses [USD](../format/usd.md) (`format:usd`): method:export-simulation-ready-openusd-with-convex-collision summary names 'usd'
- uses [USDZ](../format/usdz.md) (`format:usdz`): method:export-simulation-ready-openusd-with-convex-collision method names 'usdz'
- uses [usd-core](../tool/usd-core.md) (`tool:usd-core`): read in nirholas/three.ws at 3c76d2481b49: prompts/archive/864-nvidia-14-openusd-simready-export.md names 'usd core'
- uses [usdchecker and asset validator on every USD export](../verifier/usdchecker-and-asset-validator-on-every-usd-export.md) (`verifier:usdchecker-and-asset-validator-on-every-usd-export`): method:export-simulation-ready-openusd-with-convex-collision check names 'usdchecker'
