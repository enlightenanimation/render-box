# Accelerate raycasts and shape queries with a mesh BVH

Method · `method:accelerate-raycasts-and-shapecasts-with-a-mesh-bvh`

Build a bounding volume hierarchy over a mesh's triangles so raycasts, closest-point, intersection and selection queries run in logarithmic time, optionally in a worker and serialised for reuse.

- Source: https://github.com/gkjohnson/three-mesh-bvh/blob/9b59a78a68eddf8b5d20bc7ff2597a6aa2dc924a/API.md
- First published 2018-01-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/gkjohnson/three-mesh-bvh)
- Also called: raycast acceleration, shapecast, three-mesh-bvh
- 'three mesh bvh' also names, in rank order: `tool:three-mesh-bvh`

## When to use

A scene needs fast picking, collision, lasso selection or path tracing on dense meshes in three.js.

## Decide

SAH split for query speed, centre split for build speed; build in a worker for large meshes; serialise when the mesh is reused.

## Inputs

Indexed BufferGeometry.

## Method

Build the BVH; patch raycast to use it; use shapecast callbacks for custom queries; refit after deformation; benchmark build and query times.

## Expected artifact

Mesh with BVH answering queries quickly.

## Check

Query results equal brute-force results; benchmark compare between versions.

## Failure clue

Rebuilding every frame instead of refitting; floating-point bounds that miss grazing hits.

## Provenance

gkjohnson/three-mesh-bvh example/, API.md, benchmark/

## Links

- part of [gkjohnson/three-mesh-bvh](../repo/gkjohnson--three-mesh-bvh.md) (`repo:gkjohnson/three-mesh-bvh`): method:accelerate-raycasts-and-shapecasts-with-a-mesh-bvh provenance names 'gkjohnson three mesh bvh'
- uses [three](../tool/three.md) (`tool:three`): method:accelerate-raycasts-and-shapecasts-with-a-mesh-bvh trigger names 'three'
- uses [three-mesh-bvh](../tool/three-mesh-bvh.md) (`tool:three-mesh-bvh`): method:accelerate-raycasts-and-shapecasts-with-a-mesh-bvh provenance names 'three mesh bvh'
