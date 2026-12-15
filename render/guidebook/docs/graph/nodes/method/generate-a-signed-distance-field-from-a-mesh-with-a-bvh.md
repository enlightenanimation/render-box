# Generate a signed distance field from a mesh with a BVH

Method · `method:generate-a-signed-distance-field-from-a-mesh-with-a-bvh`

Use closest-point queries against a mesh BVH on the GPU to fill a 3D texture with signed distances, then ray-march or slice it.

- Source: https://github.com/gkjohnson/three-mesh-bvh/blob/9b59a78a68eddf8b5d20bc7ff2597a6aa2dc924a/API.md
- First published 2018-01-19 (day; repository created on GitHub) · [source](https://api.github.com/repos/gkjohnson/three-mesh-bvh)
- Also called: mesh to sdf, sdf generation

## When to use

You need an SDF of a triangle mesh for effects, collision or ray marching.

## Decide

Resolution versus memory; sign from ray parity or winding.

## Inputs

Closed mesh with BVH.

## Method

For each voxel query the closest triangle distance and sign; write a 3D texture; render with a ray-march material or slice layers to inspect.

## Expected artifact

A 3D distance texture.

## Check

Rendered slices show a zero crossing on the surface.

## Failure clue

Open meshes give wrong signs.

## Provenance

gkjohnson/three-mesh-bvh example/utils/GenerateSDFMaterial.js, RayMarchSDFMaterial.js

## Links

- part of [gkjohnson/three-mesh-bvh](../repo/gkjohnson--three-mesh-bvh.md) (`repo:gkjohnson/three-mesh-bvh`): method:generate-a-signed-distance-field-from-a-mesh-with-a-bvh provenance names 'gkjohnson three mesh bvh'
- uses [three-mesh-bvh](../tool/three-mesh-bvh.md) (`tool:three-mesh-bvh`): method:generate-a-signed-distance-field-from-a-mesh-with-a-bvh provenance names 'three mesh bvh'
