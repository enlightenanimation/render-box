# Turn one image into a GLB with a ComfyUI Hunyuan3D graph

Method · `method:turn-one-image-into-a-glb-with-a-comfyui-hunyuan3d-graph`

A fixed ComfyUI API graph: load Hunyuan3D 2.1, CLIP-vision encode the image, sample a 3D latent, decode to a voxel field, extract a surface-net mesh and save GLB; text-to-3D prepends a text-to-image step.

- Source: repo:islandmed/sculptforge
- Also called: ComfyUI 3D, Hunyuan3D 2.1, image to 3D

## When to use

A sculpting or 3D pipeline needs a base mesh from a sketch, photo or text prompt.

## Decide

Use image-only conditioning with a centred crop; a text prompt first becomes a single centred object image.

## Inputs

Input image (or prompt), Hunyuan3D 2.1 checkpoint, ComfyUI.

## Method

Load the checkpoint; encode the image with CLIP vision; build conditioning; sample the empty 3D latent (about 30 steps, flow sampling); VAE-decode with an octree resolution; voxel-to-mesh with surface nets at a threshold; save GLB; import into the sculpt app for detailing.

## Expected artifact

A GLB mesh of the object.

## Check

Mesh is watertight enough to sculpt and its silhouette matches the input from the front view.

## Failure clue

Background included in the mesh, threshold too low giving blobs, off-centre input cropping the object.

## Provenance

repo:islandmed/sculptforge integrations/comfyui/workflows/hunyuan3d-image-to-3d.json

## Links

- part of [SculptForge](../repo/islandmed--sculptforge.md) (`repo:islandmed/sculptforge`)
- uses [glTF binary (GLB)](../format/glb.md) (`format:glb`)
- uses [Hunyuan3D 2 (2MV)](../model/tencent--hunyuan3d-2.md) (`model:tencent/hunyuan3d-2`)
- uses [ComfyUI](../tool/comfyui.md) (`tool:comfyui`)
