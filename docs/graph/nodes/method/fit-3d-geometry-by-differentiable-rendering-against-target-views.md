# Fit 3D geometry by differentiable rendering against target views

Method · `method:fit-3d-geometry-by-differentiable-rendering-against-target-views`

Optimize mesh, box or tetrahedral-grid parameters by rendering them differentiably from known cameras and descending an image or point loss toward targets.

- Source: https://github.com/NVIDIAGameWorks/kaolin/blob/f91764519949386a63f808a523441f1ff38f11d7/examples/tutorial/bbox_tutorial.ipynb
- Also called: differentiable rendering, dmtet, inverse rendering, nvdiffrast fit
- 'differentiable rendering' also names, in rank order: `repo:nvidiagameworks/kaolin`
- 'inverse rendering' also names, in rank order: `method:make-a-grey-blockout-photoreal-by-target-image-and-uv-backprojection`, `repo:zexinhe/neural-lightrig`

## When to use

Recovering geometry from images or points when a parametric or implicit shape can be rendered differentiably.

## Decide

Choose the representation by topology: box or mesh for fixed topology, DMTet for changing topology.

## Inputs

Target images or point cloud, cameras, initial geometry.

## Method

Set up cameras in one convention; rasterize or render the current geometry; compute silhouette, colour or Chamfer loss; backpropagate; add regularizers (Laplacian, SDF); periodically export the mesh.

## Expected artifact

An optimized mesh matching the targets.

## Check

Loss curve converges; render from held-out cameras and compare.

## Failure clue

Mismatched camera conventions (NDC vs image space) leading to mirrored fits.

## Provenance

NVIDIAGameWorks/kaolin examples/tutorial/bbox_tutorial.ipynb, dmtet_tutorial.ipynb, camera_and_rasterization.ipynb

## Links

- part of [Kaolin](../repo/nvidiagameworks--kaolin.md) (`repo:nvidiagameworks/kaolin`): method:fit-3d-geometry-by-differentiable-rendering-against-target-views provenance names 'nvidiagameworks kaolin'
