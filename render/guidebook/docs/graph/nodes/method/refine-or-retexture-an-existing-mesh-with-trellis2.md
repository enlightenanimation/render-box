# Refine or retexture an existing mesh with TRELLIS.2

Method · `method:refine-or-retexture-an-existing-mesh-with-trellis2`

Load an existing mesh, encode it into TRELLIS.2's latent at a resolution, then either refine its geometry from a reference image or UV-unwrap it (xatlas) and paint new PBR textures from the image, comparing before and after side by side.

- Source: https://github.com/pozzettiandrea/comfyui-trellis2/blob/3e696f2cf174dba141c9efce0205e9a2d87e908a/workflows/refinement.json
- First published 2025-12-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/PozzettiAndrea/ComfyUI-TRELLIS2)
- Also called: mesh refinement, retexture mesh

## When to use

A coarse or wrapped mesh needs more detail or new textures that match a reference image.

## Decide

Refine when the shape is wrong; texture-only when the shape is right and must be kept.

## Inputs

Mesh (STL/GLB), reference image.

## Method

1) Load the mesh. 2) Encode it at 512-1024. 3a) Refine mesh with image conditioning, or 3b) UV unwrap, texture mesh, rasterise PBR. 4) Export GLB; preview original and result side by side.

## Expected artifact

A refined or retextured GLB.

## Check

Side-by-side preview; for texture-only runs the vertex positions are unchanged.

## Failure clue

Retexturing silently alters geometry; UV islands overlap after unwrap.

## Provenance

PozzettiAndrea/ComfyUI-TRELLIS2 workflows/refinement.json and standalone_texturing.json @3e696f2c

## Links

- part of [ComfyUI-TRELLIS2](../repo/pozzettiandrea--comfyui-trellis2.md) (`repo:pozzettiandrea/comfyui-trellis2`): method:refine-or-retexture-an-existing-mesh-with-trellis2 provenance names 'pozzettiandrea comfyui trellis2'
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:refine-or-retexture-an-existing-mesh-with-trellis2 inputs names 'glb'
- uses [TRELLIS.2](../model/microsoft--trellis.2.md) (`model:microsoft/trellis.2`): method:refine-or-retexture-an-existing-mesh-with-trellis2 summary names 'trellis 2'
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`): method:refine-or-retexture-an-existing-mesh-with-trellis2 provenance names 'comfyui'
